from utils import *
from gen.LiteScriptVisitor import LiteScriptVisitor
from gen.LiteScriptParser import LiteScriptParser
from antlr4 import ParserRuleContext

VarConstAccessContext = LiteScriptParser.VarConstAccessContext
TypeContext = LiteScriptParser.TypeContext
VecAccessContext = LiteScriptParser.VecAccessContext
VecShapeContext = LiteScriptParser.VecShapeContext


class Symbol:
    """Representa um símbolo na tabela de símbolos"""

    def __init__(
        self,
        name: str,
        symbol_type: Type_,
        is_const: bool = False,
    ):
        self.name = name
        self.type = symbol_type
        self.is_const = is_const


class Scope:
    """Representa um escopo de símbolos"""

    def __init__(self, name: str, parent: "Scope" = None):
        self.name = name
        self.parent = parent
        self.symbols: dict[str, Symbol] = {}

    def define(self, symbol: Symbol):
        """Define um símbolo no escopo atual"""
        self.symbols[symbol.name] = symbol

    def resolve(self, name: str):
        """Resolve um símbolo buscando no escopo atual e nos pais"""
        if name in self.symbols:
            return self.symbols[name]
        elif self.parent:
            return self.parent.resolve(name)
        return None

    def resolve_local(self, name: str):
        """Resolve um símbolo apenas no escopo atual"""
        return self.symbols.get(name)


class SemanticAnalyzer(LiteScriptVisitor):

    PRIMITIVE_TYPES = {"int", "real", "str", "bool"}

    def __init__(
        self,
        functions: dict[str, FunctionPrototype],
        classes: dict[str, ClassDefinition],
        debug_mode: bool = True,
    ):
        super().__init__()
        self.debug_mode = debug_mode
        self.error_count: int = 0

        # Informações de descoberta
        self.functions: dict[str, FunctionPrototype] = functions  # Funções descobertas
        self.classes: dict[str, ClassDefinition] = classes  # Classes descobertas
        self.current_scope = Scope("global")  # Escopo atual

        # Contexto de execução
        self.current_function: FunctionPrototype = None  # FunctionPrototype atual
        self.current_class: ClassDefinition = None  # ClassDefinition atual
        self.in_loop: bool = False  # Se está dentro de loop
        self.in_constructor: bool = False  # Se está dentro de construtor

    def _error(self, msg, ctx: ParserRuleContext):
        self.error_count += 1
        start = ctx.start if hasattr(ctx, "start") else None
        line = start.line if start and hasattr(start, "line") else "?"
        column = start.column if start and hasattr(start, "column") else "?"
        print(f"{RED}[ERRO] {msg} na linha {line}, coluna {column}{RESET}")

    def _debug(self, msg, flag_list=None):
        if flag_list:
            flags = f"{{{','.join(f'{flag}' for flag in flag_list)}}} "
        else:
            flags = ""
        if self.debug_mode:
            print(f"{BLUE}{flags}{msg}{RESET}")

    def _has_return(self, stat_block_ctx):
        """Verifica se há pelo menos um return no bloco de código"""
        if not stat_block_ctx:
            return False

        # Verifica em stat*
        if stat_block_ctx.stat():
            for stat in stat_block_ctx.stat():
                if stat.returnStat():
                    return True

        # Verifica em finalStat
        if stat_block_ctx.finalStat():
            final_stat = stat_block_ctx.finalStat()
            if final_stat.returnStat():
                return True

        return False

    def _enter_scope(self, name: str):
        """Entra em um novo escopo"""
        self.current_scope = Scope(name, self.current_scope)
        self._debug(f"Entrando no escopo: {name}")

    def _exit_scope(self):
        """Sai do escopo atual"""
        self._debug(f"Saindo do escopo: {self.current_scope.name}")
        self.current_scope = self.current_scope.parent

    def _type_exists(self, type_name: str) -> bool:
        """Verifica se um tipo existe"""
        return type_name in self.PRIMITIVE_TYPES or type_name in self.classes

    def _types_compatible(self, left, right) -> bool:
        """Verifica se dois tipos são compatíveis para atribuição"""
        # Extrai base_type se for Type_
        left_base = left.base_type if isinstance(left, Type_) else left
        right_base = right.base_type if isinstance(right, Type_) else right

        # Vetores não podem ser comparados diretamente
        if isinstance(left, Type_) and isinstance(right, Type_):
            if left.is_array or right.is_array:
                return left == right

        if left_base == right_base:
            return True

        # int pode ser atribuído a real
        if left_base == "real" and right_base == "int":
            return True

        # null pode ser atribuído a objetos
        if right_base == "null" and left_base in self.classes:
            return True

        return False

    def _get_arithmetic_result_type(self, left, right):
        """Retorna o tipo resultado de uma operação aritmética"""
        # Extrai base_type se for Type_
        left_base = left.base_type if isinstance(left, Type_) else left
        right_base = right.base_type if isinstance(right, Type_) else right

        # Se pelo menos um é real, o resultado é real
        if left_base == "real" or right_base == "real":
            return Type_("real")
        # Se ambos são int, o resultado é int
        if left_base == "int" and right_base == "int":
            return Type_("int")
        return None  # Tipos incompatíveis

    def _extract_type_from_ctx(self, type_ctx: TypeContext) -> Type_:
        """Extrai informações de tipo de um contexto"""
        base_type = None
        is_array = False
        array_dims = []

        if type_ctx.PRIMTYPE():
            base_type = type_ctx.PRIMTYPE().getText()
        elif type_ctx.ID():
            base_type = type_ctx.ID().getText()

        if type_ctx.vecShape():
            is_array = True
            vec_shape: VecShapeContext = type_ctx.vecShape()
            for i in range(len(vec_shape.INT())):
                dim = int(vec_shape.INT(i).getText())
                array_dims.append(dim)

        return Type_(base_type, is_array=is_array, array_dims=array_dims)

    def _get_vec_str(self, vec_type: Type_) -> str:
        """Retorna a representação em string de um tipo de vetor"""
        array_str = "".join([f"[{dim}]" for dim in vec_type.array_dims])
        return f"{vec_type.base_type}{array_str}"

    def _validate_vec_inst(self, var_type: Type_, vec_inst_type: Type_, ctx) -> str:
        """Valida se uma expressão de vetor é compatível com o tipo da variável"""
        has_error = False
        if var_type.is_array:
            # Verifica dimensões e compatibilidade de base
            if (
                var_type.array_dims != vec_inst_type.array_dims
                or not self._types_compatible(
                    var_type.base_type, vec_inst_type.base_type
                )
            ):
                has_error = True
        else:
            has_error = True
        if has_error:
            self._error(
                f"Não é possível atribuir '{vec_inst_type}' a '{var_type}'",
                ctx,
            )

    def _resolve_var_const_access(
        self,
        var_access_ctx: VarConstAccessContext,
        ctx: ParserRuleContext,
    ) -> tuple:
        """Resolve varConstAccess e retorna (nome, símbolo, tipo)"""
        # Caso 1: ID simples
        if var_access_ctx.ID():
            var_name = var_access_ctx.ID().getText()
            symbol = self.current_scope.resolve(var_name)
            if not symbol:
                self._error(f"Variável '{var_name}' não foi declarada", ctx)
                return (var_name, None, None)
            return (var_name, symbol, symbol.type)

        # Caso 2: vecAccess (vetor)
        elif var_access_ctx.vecAccess():
            vec_ctx: VecAccessContext = var_access_ctx.vecAccess()
            vec_name = vec_ctx.ID().getText()
            symbol = self.current_scope.resolve(vec_name)

            if not symbol:
                self._error(f"Vetor '{vec_name}' não foi declarado", ctx)
                return (vec_name, None, None)

            if not symbol.type.is_array:
                self._error(f"'{vec_name}' não é um vetor", ctx)
                return (vec_name, symbol, None)

            # Verifica número de dimensões
            num_indices = len(vec_ctx.expr())
            if num_indices != len(symbol.type.array_dims):
                self._error(
                    f"Vetor '{vec_name}' requer {len(symbol.type.array_dims)} índice(s), mas {num_indices} foi(ram) fornecido(s)",
                    ctx,
                )
                return (vec_name, symbol, None)

            # Verifica tipo dos índices
            for idx_ctx in vec_ctx.expr():
                idx_type = self.visit(idx_ctx)
                idx_base = (
                    idx_type.base_type if isinstance(idx_type, Type_) else idx_type
                )
                if idx_type and idx_base != "int":
                    self._error(
                        f"Índice de vetor deve ser 'int', encontrado '{idx_base}'",
                        ctx,
                    )
                    return (vec_name, symbol, None)

            # Retorna Type_ do elemento base (não é mais vetor)
            return (vec_name, symbol, Type_(symbol.type.base_type))

        return (None, None, None)

    def _extract_name_from_var_const_access(
        self, var_access_ctx: VarConstAccessContext
    ) -> str:
        """Extrai apenas o nome de um varConstAccess sem validar escopo"""
        if var_access_ctx.ID():
            return var_access_ctx.ID().getText()
        elif var_access_ctx.vecAccess():
            return var_access_ctx.vecAccess().ID().getText()
        return None

    def _validate_vec_access_indices(
        self,
        symbol: Symbol | ClassAttribute,
        var_access_ctx: VarConstAccessContext,
        ctx: ParserRuleContext,
    ) -> bool:
        """Valida os índices de um vecAccess (se for vecAccess), retorna True se válido"""
        if not var_access_ctx.vecAccess():
            return True  # Não é vecAccess, então é válido

        vec_ctx = var_access_ctx.vecAccess()

        # Verifica número de dimensões
        num_indices = len(vec_ctx.expr())
        symbol_type = symbol.type if hasattr(symbol, "type") else symbol
        if symbol and num_indices != len(symbol_type.array_dims):
            self._error(
                f"Vetor '{symbol.name}' requer {len(symbol_type.array_dims)} índice(s), mas {num_indices} foi(ram) fornecido(s)",
                ctx,
            )
            return False

        # Valida tipo dos índices (devem ser int)
        for idx_ctx in vec_ctx.expr():
            idx_type = self.visit(idx_ctx)
            idx_base = idx_type.base_type if isinstance(idx_type, Type_) else idx_type
            if idx_type and idx_base != "int":
                self._error(
                    f"Índice de vetor deve ser 'int', encontrado '{idx_base}'",
                    ctx,
                )
                return False

        return True

    def _reject_arrays(self, op: str, ctx, left: Type_, right: Type_ = None) -> bool:
        """Rejeita operações entre vetores"""
        if left.is_array or (right and right.is_array):
            self._error(f"Operador '{op}' não suporta vetores", ctx)
            return True
        return False

    # ===== VISITADORES PRINCIPAIS =====

    def visitProg(self, ctx):
        """Analisa o programa principal"""
        self._debug("Iniciando análise semântica")

        # Adiciona todas as funções e classes ao escopo global
        for func_name, func_proto in self.functions.items():
            symbol = Symbol(func_name, func_proto.return_type)
            self.current_scope.define(symbol)

        for class_name in self.classes.keys():
            symbol = Symbol(class_name, Type_(class_name))
            self.current_scope.define(symbol)

        # Analisa o corpo do programa
        self.visit(ctx.statBlock())

        return self.error_count == 0

    def visitStatBlock(self, ctx):
        """Visita bloco de statements"""
        for stat in ctx.stat():
            self.visit(stat)
        self.visit(ctx.finalStat())

    def visitStat(self, ctx):
        """Visita um statement"""
        for child in ctx.children:
            txt = child.getText() if hasattr(child, "getText") else str(child)
            if txt not in [";", "\n", "\r", ""]:
                self.visit(child)

    def visitFinalStat(self, ctx):
        """Visita um statement final"""
        for child in ctx.children:
            txt = child.getText() if hasattr(child, "getText") else str(child)
            if txt not in [";", "\n", "\r", ""]:
                self.visit(child)

    # ===== VARIÁVEIS E CONSTANTES =====

    def visitVarDecl(self, ctx):
        var_type = self._extract_type_from_ctx(ctx.type_())
        var_name = ctx.ID().getText()
        op = ctx.ASSIGNOP().getText() if ctx.ASSIGNOP() else None
        if not self._type_exists(var_type.base_type):
            self._error(f"Tipo '{var_type.base_type}' não existe", ctx)
            return None
        if self.current_scope.resolve_local(var_name):
            self._error(f"Identificador '{var_name}' já declarado neste escopo", ctx)
            return None
        if op and op != "=":
            self._error(f"Operador inválido '{op}' na declaração de constante", ctx)
            return None
        symbol = Symbol(var_name, var_type)
        self.current_scope.define(symbol)
        if ctx.expr():
            expr_type = self.visit(ctx.expr())
            if expr_type and not self._types_compatible(var_type, expr_type):
                self._error(
                    f"Não é possível atribuir '{expr_type}' a '{var_type}'",
                    ctx,
                )
        elif ctx.vecInst():
            vec_inst_type = self.visit(ctx.vecInst())
            if vec_inst_type:
                self._validate_vec_inst(var_type, vec_inst_type, ctx)

        return None

    def visitVarListDecl(self, ctx):
        var_type = self._extract_type_from_ctx(ctx.type_())
        if not self._type_exists(var_type.base_type):
            self._error(f"Tipo '{var_type.base_type}' não existe", ctx)
            return None
        for id_node in ctx.ID():
            var_name = id_node.getText()
            if self.current_scope.resolve_local(var_name):
                self._error(
                    f"Identificador '{var_name}' já declarado neste escopo", ctx
                )
                continue
            symbol = Symbol(var_name, var_type)
            self.current_scope.define(symbol)
        return None

    def visitConstDecl(self, ctx):
        const_type = self._extract_type_from_ctx(ctx.type_())
        const_name = ctx.ID().getText()
        op = ctx.ASSIGNOP().getText()
        if not self._type_exists(const_type.base_type):
            self._error(f"Tipo '{const_type.base_type}' não existe", ctx)
            return None
        if self.current_scope.resolve_local(const_name):
            self._error(f"Identificador '{const_name}' já declarado neste escopo", ctx)
            return None
        if op != "=":
            self._error(f"Operador inválido '{op}' na declaração de constante", ctx)
            return None
        symbol = Symbol(const_name, const_type, is_const=True)
        self.current_scope.define(symbol)
        if ctx.expr():
            expr_type = self.visit(ctx.expr())
            if expr_type and not self._types_compatible(const_type, expr_type):
                self._error(
                    f"Não é possível atribuir '{expr_type}' a '{const_type}'",
                    ctx,
                )
        elif ctx.vecInst():
            vec_inst_type = self.visit(ctx.vecInst())
            if vec_inst_type:
                self._validate_vec_inst(const_type, vec_inst_type, ctx)
        return None

    def visitVecInst(self, ctx):
        # Constrói Type_ para a instância de vetor
        element_base_type = None
        array_dims = [len(ctx.expr()) + len(ctx.vecInst())]
        internal_dims = None

        # Elementos escalares
        for expr_ctx in ctx.expr():
            expr_type: Type_ = self.visit(expr_ctx)
            if expr_type:
                if element_base_type is None:
                    element_base_type = expr_type.base_type
                else:
                    # Tipos heterogêneos nos elementos não são permitidos
                    if element_base_type != expr_type.base_type:
                        self._error(
                            "Tipos de elementos do vetor são inconsistentes", ctx
                        )
                        return None
            else:
                self._error("Tipo inválido em valor de vetor", ctx)
                return None

        # Elementos vetoriais (aninhados)
        for vec_inst_ctx in ctx.vecInst():
            vec_inst_type: Type_ = self.visit(vec_inst_ctx)
            if vec_inst_type:
                # vec_inst_type é Type_
                element_base_type = vec_inst_type.base_type
                if internal_dims is None:
                    internal_dims = vec_inst_type.array_dims
                elif internal_dims != vec_inst_type.array_dims:
                    self._error("Dimensões internas do vetor são inconsistentes", ctx)
                    return None
            else:
                self._error("Tipo inválido em valor de vetor", ctx)
                return None

        # Retorna Type_ de vetor
        if internal_dims:
            array_dims.extend(internal_dims)
        return Type_(element_base_type, is_array=True, array_dims=array_dims)

    # ===== CLASSES =====

    def visitClassDecl(self, ctx):
        class_name = ctx.ID().getText()
        class_def = self.classes[class_name]
        self._debug(f"Analisando classe: {class_name}")
        self.current_class = class_def
        if ctx.classConstructor():
            self.visit(ctx.classConstructor())
        for method_ctx in ctx.classMethod():
            self.visit(method_ctx)
        self.current_class = None

    def visitClassConstructor(self, ctx):
        constructor_name = ctx.ID().getText()
        self._debug(f"Analisando construtor: {constructor_name}")
        self._enter_scope(f"constructor_{constructor_name}")
        self.in_constructor = True
        self.current_function = self.current_class.constructor
        if ctx.paramList():
            for param in self.current_class.constructor.params:
                type_ = Type_(
                    param.type.base_type,
                    is_array=param.type.is_array,
                    array_dims=param.type.array_dims,
                )
                symbol = Symbol(param.name, type_)
                if self.current_scope.resolve_local(param.name):
                    self._error(f"Parâmetro '{param.name}' já declarado", ctx)
                else:
                    self.current_scope.define(symbol)
        self.visit(ctx.statBlock())
        self.in_constructor = False
        self.current_function = None
        self._exit_scope()

    def visitClassMethod(self, ctx):
        method_name = ctx.ID().getText()
        method_proto = self.current_class.methods[method_name]
        self._debug(f"Analisando método: {method_name}")
        self._enter_scope(f"method_{method_name}")
        self.current_function = method_proto
        if ctx.paramList():
            for param in method_proto.params:
                type_ = Type_(
                    param.type.base_type,
                    is_array=param.type.is_array,
                    array_dims=param.type.array_dims,
                )
                symbol = Symbol(param.name, type_)
                if self.current_scope.resolve_local(param.name):
                    self._error(f"Parâmetro '{param.name}' já declarado", ctx)
                else:
                    self.current_scope.define(symbol)
        self.visit(ctx.statBlock())

        # Métodos não-void devem ter return
        if method_proto.return_type.base_type != "void" and not self._has_return(
            ctx.statBlock()
        ):
            self._error(
                f"Método '{method_name}' de tipo '{method_proto.return_type}' deve ter um 'return'",
                ctx,
            )

        self.current_function = None
        self._exit_scope()

    def visitNewObject(self, ctx):
        class_name = ctx.ID().getText()
        if class_name not in self.classes:
            self._error(f"Classe '{class_name}' não foi declarada", ctx)
            return None
        class_def = self.classes[class_name]
        args = []
        if ctx.argList():
            for expr_ctx in ctx.argList().expr():
                arg_type = self.visit(expr_ctx)
                args.append(arg_type)
        if len(args) != len(class_def.constructor.params):
            self._error(
                f"Construtor de '{class_name}' espera {len(class_def.constructor.params)} argumentos, recebeu {len(args)}",
                ctx,
            )
        else:
            for i, (arg_type, param) in enumerate(
                zip(args, class_def.constructor.params)
            ):
                if arg_type and not self._types_compatible(param.type, arg_type):
                    self._error(
                        f"Argumento {i+1} do construtor: esperado '{param.type}', encontrado '{arg_type}'",
                        ctx,
                    )
        return Type_(class_name)

    def visitAttrAccess(self, ctx):
        accesses: list[VarConstAccessContext] = ctx.varConstAccess()
        if not accesses:
            return None

        # Resolve primeiro acesso (objeto base)
        obj_name, symbol, obj_type = self._resolve_var_const_access(accesses[0], ctx)
        if not symbol or not obj_type:
            return None
        obj_base = obj_type.base_type if isinstance(obj_type, Type_) else obj_type
        if obj_base not in self.classes:
            self._error(f"'{obj_name}' não é um objeto", ctx)
            return None

        current_class = self.classes[obj_base]

        # Resolve acessos subsequentes (atributos)
        for i in range(1, len(accesses)):
            access = accesses[i]

            attr_name = self._extract_name_from_var_const_access(access)
            if not attr_name:
                return None

            if attr_name not in current_class.attributes:
                self._error(
                    f"Classe '{current_class.name}' não tem atributo '{attr_name}'",
                    ctx,
                )
                return None

            attr = current_class.attributes[attr_name]
            if not self._validate_vec_access_indices(attr, access, ctx):
                return None

            # Determina o tipo de retorno
            if access.vecAccess():
                # Se é vecAccess, retorna tipo do elemento base
                return_type = Type_(attr.type.base_type)
            else:
                # Se não, retorna tipo completo do atributo
                return_type = attr.type

            if i < len(accesses) - 1:
                if attr.type.base_type not in self.classes:
                    self._error(f"'{attr_name}' não é um objeto", ctx)
                    return None
                current_class = self.classes[attr.type.base_type]
            else:
                return return_type

        return None

    def visitMethodCall(self, ctx):
        accesses = ctx.varConstAccess()

        # Resolve primeiro acesso (objeto base)
        obj_name, symbol, obj_type = self._resolve_var_const_access(accesses[0], ctx)
        if not symbol or not obj_type:
            return None

        obj_base = obj_type.base_type if isinstance(obj_type, Type_) else obj_type
        if obj_base not in self.classes:
            self._error(f"'{obj_name}' não é um objeto", ctx)
            return None

        current_class = self.classes[obj_base]

        # Resolve acessos intermediários (atributos)
        for i in range(1, len(accesses)):
            attr_name = self._extract_name_from_var_const_access(accesses[i])
            if not attr_name:
                return None

            if attr_name not in current_class.attributes:
                self._error(
                    f"Classe '{current_class.name}' não tem atributo '{attr_name}'",
                    ctx,
                )
                return None

            attr = current_class.attributes[attr_name]
            if not self._validate_vec_access_indices(attr, accesses[i], ctx):
                return None
            if attr.type.base_type not in self.classes:
                self._error(f"'{attr_name}' não é um objeto", ctx)
                return None
            current_class = self.classes[attr.type.base_type]

        method_name = ctx.ID().getText()
        if method_name not in current_class.methods:
            self._error(
                f"Classe '{current_class.name}' não tem método '{method_name}'",
                ctx,
            )
            return None

        method = current_class.methods[method_name]
        args = []
        if ctx.argList():
            for expr_ctx in ctx.argList().expr():
                arg_type = self.visit(expr_ctx)
                args.append(arg_type)

        if len(args) != len(method.params):
            self._error(
                f"Método '{method_name}' espera {len(method.params)} argumentos, recebeu {len(args)}",
                ctx,
            )
        else:
            for i, (arg_type, param) in enumerate(zip(args, method.params)):
                if arg_type and not self._types_compatible(param.type, arg_type):
                    self._error(
                        f"Argumento {i+1} de '{method_name}': esperado '{param.type}', encontrado '{arg_type}'",
                        ctx,
                    )

        return method.return_type

    def visitThisAttrAccess(self, ctx):
        if not self.current_class:
            self._error("'this' só pode ser usado dentro de uma classe", ctx)
            return None

        accesses = ctx.varConstAccess()
        if not accesses:
            return None

        current_class = self.current_class

        for i, access in enumerate(accesses):
            attr_name = self._extract_name_from_var_const_access(access)
            if not attr_name:
                return None

            if attr_name not in current_class.attributes:
                self._error(
                    f"Classe '{current_class.name}' não tem atributo '{attr_name}'",
                    ctx,
                )
                return None

            attr = current_class.attributes[attr_name]
            if not self._validate_vec_access_indices(attr, access, ctx):
                return None

            # Determina o tipo de retorno
            if access.vecAccess():
                # Se é vecAccess, retorna tipo do elemento base
                return_type = Type_(attr.type.base_type)
            else:
                # Se não, retorna tipo completo do atributo
                return_type = attr.type

            if i < len(accesses) - 1:
                if attr.type.base_type not in self.classes:
                    self._error(f"'{attr_name}' não é um objeto", ctx)
                    return None
                current_class = self.classes[attr.type.base_type]
            else:
                return return_type

        return None

    def visitThisMethodCall(self, ctx):
        if not self.current_class:
            self._error("'this' só pode ser usado dentro de uma classe", ctx)
            return None

        current_class = self.current_class

        # Resolve acessos intermediários (atributos)
        accesses = ctx.varConstAccess()
        for access in accesses:
            attr_name = self._extract_name_from_var_const_access(access)
            if not attr_name:
                return None

            if attr_name not in current_class.attributes:
                self._error(
                    f"Classe '{current_class.name}' não tem atributo '{attr_name}'",
                    ctx,
                )
                return None

            attr = current_class.attributes[attr_name]
            if not self._validate_vec_access_indices(attr, access, ctx):
                return None
            if attr.type.base_type not in self.classes:
                self._error(f"'{attr_name}' não é um objeto", ctx)
                return None
            current_class = self.classes[attr.type.base_type]

        method_name = ctx.ID().getText()
        if method_name not in current_class.methods:
            self._error(
                f"Classe '{current_class.name}' não tem método '{method_name}'", ctx
            )
            return None

        method = current_class.methods[method_name]
        args = []
        if ctx.argList():
            for expr_ctx in ctx.argList().expr():
                arg_type = self.visit(expr_ctx)
                args.append(arg_type)

        if len(args) != len(method.params):
            self._error(
                f"Método '{method_name}' espera {len(method.params)} argumentos, recebeu {len(args)}",
                ctx,
            )
        else:
            for i, (arg_type, param) in enumerate(zip(args, method.params)):
                if arg_type and not self._types_compatible(param.type, arg_type):
                    self._error(
                        f"Argumento {i+1} de '{method_name}': esperado '{param.type}', encontrado '{arg_type}'",
                        ctx,
                    )

        return method.return_type

    # ===== FUNÇÕES =====

    def visitFuncDecl(self, ctx):
        func_name = ctx.ID().getText()
        func_proto = self.functions[func_name]
        self._enter_scope(f"function_{func_name}")
        self.current_function = func_proto
        if ctx.paramList():
            for param in func_proto.params:
                type_ = Type_(
                    param.type.base_type,
                    is_array=param.type.is_array,
                    array_dims=param.type.array_dims,
                )
                symbol = Symbol(param.name, type_)
                if self.current_scope.resolve_local(param.name):
                    self._error(f"Parâmetro '{param.name}' já declarado", ctx)
                else:
                    self.current_scope.define(symbol)
        self.visit(ctx.statBlock())

        # Funções não-void devem ter return
        if func_proto.return_type.base_type != "void" and not self._has_return(
            ctx.statBlock()
        ):
            self._error(
                f"Função '{func_name}' de tipo '{func_proto.return_type}' deve ter um 'return'",
                ctx,
            )

        self.current_function = None
        self._exit_scope()

    def visitReturnStat(self, ctx):
        if not self.current_function:
            self._error("'return' só pode ser usado dentro de uma função", ctx)
            return None

        has_expr = ctx.expr() is not None
        expected_type = self.current_function.return_type
        is_constructor = self.current_function.name == "constructor"

        # Funções void ou construtores devem ter return vazio
        if expected_type.base_type == "void" or is_constructor:
            if has_expr:
                self._error("Função 'void' ou construtor não deve retornar valor", ctx)
        # Funções não-void devem ter return com expressão
        else:
            if not has_expr:
                self._error(
                    f"Função de tipo '{expected_type}' deve retornar um valor", ctx
                )
            else:
                expr_type = self.visit(ctx.expr())
                if expr_type and not self._types_compatible(expected_type, expr_type):
                    self._error(
                        f"Tipo de retorno incompatível: esperado '{expected_type}', encontrado '{expr_type}'",
                        ctx,
                    )
        return None

    def visitFuncCall(self, ctx):
        if ctx.printStat():
            for expr_ctx in ctx.printStat().expr():
                self.visit(expr_ctx)
            return Type_("void")
        elif ctx.inputStat():
            for id_node in ctx.inputStat().ID():
                var_name = id_node.getText()
                symbol = self.current_scope.resolve(var_name)
                if not symbol:
                    self._error(f"Variável '{var_name}' não foi declarada", ctx)
            return Type_("void")
        elif ctx.castStat():
            return self.visit(ctx.castStat())
        else:
            func_name = ctx.ID().getText()
            if func_name not in self.functions:
                self._error(f"Função '{func_name}' não foi declarada", ctx)
                return None
            func_proto = self.functions[func_name]
            args = []
            if ctx.argList():
                for expr_ctx in ctx.argList().expr():
                    arg_type = self.visit(expr_ctx)
                    args.append(arg_type)
            if len(args) != len(func_proto.params):
                self._error(
                    f"Função '{func_name}' espera {len(func_proto.params)} argumentos, recebeu {len(args)}",
                    ctx,
                )
            else:
                for i, (arg_type, param) in enumerate(zip(args, func_proto.params)):
                    if arg_type and not self._types_compatible(param.type, arg_type):
                        self._error(
                            f"Argumento {i+1} de '{func_name}': esperado '{param.type}', encontrado '{arg_type}'",
                            ctx,
                        )
            return func_proto.return_type

    # ===== ATRIBUIÇÕES =====

    def visitVarAssign(self, ctx):
        var_access = ctx.varConstAccess()
        var_name, symbol, var_type = self._resolve_var_const_access(var_access, ctx)

        if not symbol or not var_type:
            return None

        if symbol.is_const:
            self._error(f"Não é possível atribuir à constante '{var_name}'", ctx)
            return None

        if var_type.is_array:
            self._error(
                f"Não é possível atribuir diretamente a vetor '{var_name}'", ctx
            )
            return None

        expr_type = self.visit(ctx.expr())
        if expr_type and not self._types_compatible(var_type, expr_type):
            self._error(f"Não é possível atribuir '{expr_type}' a '{var_type}'", ctx)

        return None

    def visitAttrAssign(self, ctx):
        attr_type = self.visit(ctx.attrAccess())
        expr_type = self.visit(ctx.expr())
        if attr_type.is_array:
            self._error("Não é possível atribuir diretamente a um vetor", ctx)
            return None
        if attr_type and expr_type and not self._types_compatible(attr_type, expr_type):
            self._error(f"Não é possível atribuir '{expr_type}' a '{attr_type}'", ctx)
        return None

    def visitThisAttrAssign(self, ctx):
        if not self.current_class:
            self._error("'this' só pode ser usado dentro de uma classe", ctx)
            return None
        attr_type = self.visit(ctx.thisAttrAccess())
        expr_type = self.visit(ctx.expr())
        if attr_type.is_array:
            self._error("Não é possível atribuir diretamente a um vetor", ctx)
            return None
        if attr_type and expr_type and not self._types_compatible(attr_type, expr_type):
            self._error(f"Não é possível atribuir '{expr_type}' a '{attr_type}'", ctx)
        return None

    def visitIncOpVarAccess(self, ctx):
        var_access = ctx.varConstAccess()
        var_name, symbol, var_type = self._resolve_var_const_access(var_access, ctx)

        if not symbol or not var_type:
            return None

        if symbol.is_const:
            self._error(f"Não é possível modificar a constante '{var_name}'", ctx)
            return None

        var_base = var_type.base_type if isinstance(var_type, Type_) else var_type
        if var_base not in ["int", "real"]:
            self._error(
                f"Operador '{ctx.INCOP().getText()}' requer tipo numérico, encontrado '{var_base}'",
                ctx,
            )
            return None

        return var_type

    def visitIncOpAttrAccess(self, ctx):
        attr_type = self.visit(ctx.attrAccess())
        attr_base = attr_type.base_type if isinstance(attr_type, Type_) else attr_type
        if attr_base not in ["int", "real"]:
            self._error(
                f"Operador '{ctx.INCOP().getText()}' requer tipo numérico, encontrado '{attr_base}'",
                ctx,
            )
            return None
        return attr_type

    def visitIncOpThisAttrAccess(self, ctx):
        attr_type = self.visit(ctx.thisAttrAccess())
        attr_base = attr_type.base_type if isinstance(attr_type, Type_) else attr_type
        if attr_base not in ["int", "real"]:
            self._error(
                f"Operador '{ctx.INCOP().getText()}' requer tipo numérico, encontrado '{attr_base}'",
                ctx,
            )
            return None
        return attr_type

    # ===== CONTROLE DE FLUXO =====

    def visitIfStat(self, ctx):
        for expr_ctx in ctx.expr():
            cond_type = self.visit(expr_ctx)
            cond_base = (
                cond_type.base_type if isinstance(cond_type, Type_) else cond_type
            )
            if cond_type and cond_base != "bool":
                self._error(
                    f"Condição deve ser 'bool', encontrado '{cond_base}'", expr_ctx
                )
        for stat_block in ctx.statBlock():
            self._enter_scope("if")
            self.visit(stat_block)
            self._exit_scope()
        return None

    def visitForStat(self, ctx):
        self._enter_scope("for")
        self.in_loop = True
        if ctx.forLeftStat():
            self.visit(ctx.forLeftStat())
        if ctx.expr():
            cond_type = self.visit(ctx.expr())
            cond_base = (
                cond_type.base_type if isinstance(cond_type, Type_) else cond_type
            )
            if cond_type and cond_base != "bool":
                self._error(
                    f"Condição do for deve ser 'bool', encontrado '{cond_base}'",
                    ctx.expr(),
                )
        if ctx.forRightStat():
            self.visit(ctx.forRightStat())
        self.visit(ctx.statBlock())
        self.in_loop = False
        self._exit_scope()
        return None

    def visitWhileStat(self, ctx):
        cond_type = self.visit(ctx.expr())
        cond_base = cond_type.base_type if isinstance(cond_type, Type_) else cond_type
        if cond_type and cond_base != "bool":
            self._error(
                f"Condição do while deve ser 'bool', encontrado '{cond_base}'",
                ctx.expr(),
            )
        self._enter_scope("while")
        self.in_loop = True
        self.visit(ctx.statBlock())
        self.in_loop = False
        self._exit_scope()
        return None

    def visitBreakStat(self, ctx):
        if not self.in_loop:
            self._error("'break' só pode ser usado dentro de loop (for/while)", ctx)
        return None

    # ===== FUNÇÕES NATIVAS =====

    def visitCastStat(self, ctx):
        target_type = ctx.PRIMTYPE().getText()
        expr_type = self.visit(ctx.expr())
        expr_base = expr_type.base_type if isinstance(expr_type, Type_) else expr_type

        # Cast é válido entre tipos numéricos
        if target_type in ["int", "real", "bool"]:
            if expr_base not in ["int", "real", "bool"]:
                self._error(
                    f"Não é possível fazer cast de '{expr_base}' para '{target_type}'",
                    ctx,
                )
                return None
        elif target_type == "str":
            # Qualquer tipo pode ser convertido para string
            pass
        else:
            self._error(f"Tipo de cast inválido: '{target_type}'", ctx)
            return None

        return Type_(target_type)

    # ===== EXPRESSÕES BÁSICAS =====

    def visitIntExpr(self, ctx):
        return Type_("int")

    def visitRealExpr(self, ctx):
        return Type_("real")

    def visitBoolExpr(self, ctx):
        return Type_("bool")

    def visitStrExpr(self, ctx):
        return Type_("str")

    def visitNullExpr(self, ctx):
        return Type_("null")

    def visitAttrExpr(self, ctx):
        return self.visit(ctx.attrAccess())

    def visitMethodExpr(self, ctx):
        return self.visit(ctx.methodCall())

    def visitThisAttrExpr(self, ctx):
        return self.visit(ctx.thisAttrAccess())

    def visitNewExpr(self, ctx):
        return self.visit(ctx.newObject())

    def visitThisMethodExpr(self, ctx):
        return self.visit(ctx.thisMethodCall())

    def visitFuncExpr(self, ctx):
        return self.visit(ctx.funcCall())

    def visitParensExpr(self, ctx):
        return self.visit(ctx.expr())

    def visitIdExpr(self, ctx):
        id_name = ctx.ID().getText()
        symbol = self.current_scope.resolve(id_name)
        if not symbol:
            self._error(f"Identificador '{id_name}' não foi declarado", ctx)
            return None
        return symbol.type

    def visitVarConstExpr(self, ctx):
        var_access: VarConstAccessContext = ctx.varConstAccess()

        # Caso 1: ID simples
        if var_access.ID():
            var_name = var_access.ID().getText()
            symbol = self.current_scope.resolve(var_name)
            if not symbol:
                self._error(f"Variável '{var_name}' não foi declarada", ctx)
                return None
            return symbol.type

        # Caso 2: vecAccess (vetor)
        elif var_access.vecAccess():
            vec_ctx: VecAccessContext = var_access.vecAccess()
            vec_name = vec_ctx.ID().getText()
            symbol = self.current_scope.resolve(vec_name)

            if not symbol:
                self._error(f"Vetor '{vec_name}' não foi declarado", ctx)
                return None

            if not symbol.type.is_array:
                self._error(f"'{vec_name}' não é um vetor", ctx)
                return None

            # Verifica número de dimensões
            num_indices = len(vec_ctx.expr())
            if num_indices != len(symbol.type.array_dims):
                self._error(
                    f"Vetor '{vec_name}' requer {len(symbol.type.array_dims)} índice(s), mas {num_indices} foi(ram) fornecido(s)",
                    ctx,
                )
                return None

            # Verifica tipo dos índices
            for idx_ctx in vec_ctx.expr():
                idx_type = self.visit(idx_ctx)
                idx_base = (
                    idx_type.base_type if isinstance(idx_type, Type_) else idx_type
                )
                if idx_type and idx_base != "int":
                    self._error(
                        f"Índice de vetor deve ser 'int', encontrado '{idx_base}'",
                        ctx,
                    )
                    return None

            # Retorna Type_ do elemento base (não mais vetor)
            return Type_(symbol.type.base_type)

        return None

    # ===== OPERAÇÕES =====

    def visitUnaryOpExpr(self, ctx):
        expr_type: Type_ = self.visit(ctx.expr())
        op = ctx.ADDOP().getText()
        if self._reject_arrays(op, ctx, expr_type):
            return None
        expr_base = expr_type.base_type
        if expr_type and expr_base not in ["int", "real"]:
            self._error(
                f"Operador '{op}' requer tipo numérico, encontrado '{expr_base}'", ctx
            )
            return None
        return expr_type

    def visitNotOpExpr(self, ctx):
        expr_type: Type_ = self.visit(ctx.expr())
        if self._reject_arrays("!", ctx, expr_type):
            return None
        expr_base = expr_type.base_type
        if expr_type and expr_base != "bool":
            self._error(
                f"Operador '!' requer tipo 'bool', encontrado '{expr_base}'", ctx
            )
            return None
        return Type_("bool")

    def visitIncOpExpr(self, ctx):
        return self.visit(ctx.incDecStat())

    def visitExpOpExpr(self, ctx):
        exprs = ctx.expr()
        left: Type_ = self.visit(exprs[0])
        right: Type_ = self.visit(exprs[1])
        if self._reject_arrays("**", ctx, left, right):
            return None
        left_base = left.base_type
        right_base = right.base_type
        if left and left_base != "int":
            self._error(
                f"Operador '**' requer tipo 'int', encontrado '{left_base}'", ctx
            )
            return None
        if right and right_base != "int":
            self._error(
                f"Operador '**' requer tipo 'int', encontrado '{right_base}'", ctx
            )
            return None
        return self._get_arithmetic_result_type(left, right)

    def visitMulOpExpr(self, ctx):
        exprs = ctx.expr()
        left: Type_ = self.visit(exprs[0])
        right: Type_ = self.visit(exprs[1])
        op = ctx.MULOP().getText()

        if self._reject_arrays(op, ctx, left, right):
            return None

        left_base = left.base_type
        right_base = right.base_type
        if op == "%":
            # Operador % requer tipos inteiros
            if left and left_base != "int":
                self._error(
                    f"Operador '%' requer tipo 'int', encontrado '{left_base}'", ctx
                )
                return None
            if right and right_base != "int":
                self._error(
                    f"Operador '%' requer tipo 'int', encontrado '{right_base}'", ctx
                )
                return None
            return Type_("int")
        else:
            if left and left_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{left_base}'",
                    ctx,
                )
                return None
            if right and right_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{right_base}'",
                    ctx,
                )
                return None
            return self._get_arithmetic_result_type(left, right)

    def visitAddOpExpr(self, ctx):
        exprs = ctx.expr()
        left: Type_ = self.visit(exprs[0])
        right: Type_ = self.visit(exprs[1])

        # Verifica o operador
        op = ctx.ADDOP().getText()

        if self._reject_arrays(op, ctx, left, right):
            return None

        left_base = left.base_type
        right_base = right.base_type

        # Se é +, pode ser concatenação de strings ou operação aritmética
        if op == "+":
            # Se ambos são strings, é concatenação
            if left_base == "str" and right_base == "str":
                return Type_("str")
            # Se ambos são numéricos, é soma
            elif left_base in ["int", "real"] and right_base in ["int", "real"]:
                return self._get_arithmetic_result_type(left, right)
            else:
                self._error(
                    f"Operador '+' não suporta '{left_base}' e '{right_base}'", ctx
                )
                return None
        else:
            # Operador - requer tipos numéricos
            if left and left_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{left_base}'",
                    ctx,
                )
                return None
            if right and right_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{right_base}'",
                    ctx,
                )
                return None
            return self._get_arithmetic_result_type(left, right)

    def visitRelOpExpr(self, ctx):
        exprs = ctx.expr()
        left: Type_ = self.visit(exprs[0])
        right: Type_ = self.visit(exprs[1])
        op = ctx.RELOP().getText()
        if self._reject_arrays(op, ctx, left, right):
            return None
        left_base = left.base_type
        right_base = right.base_type
        if op in ["==", "!="]:
            # Igualdade pode comparar qualquer tipo
            if not self._types_compatible(left, right) and not self._types_compatible(
                right, left
            ):
                self._error(
                    f"Operador '{op}' não pode comparar '{left_base}' com '{right_base}'",
                    ctx,
                )
        else:
            # Outros operadores relacionais requerem tipos numéricos
            if left_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{left_base}'",
                    ctx,
                )
            if right_base not in ["int", "real"]:
                self._error(
                    f"Operador '{op}' requer tipos numéricos, encontrado '{right_base}'",
                    ctx,
                )

        return Type_("bool")

    def visitLogicOpExpr(self, ctx):
        exprs = ctx.expr()
        left: Type_ = self.visit(exprs[0])
        right: Type_ = self.visit(exprs[1])
        op = ctx.LOGICOP().getText()
        if self._reject_arrays(op, ctx, left, right):
            return None
        left_base = left.base_type
        right_base = right.base_type
        if left_base != "bool":
            self._error(
                f"Operador '{op}' requer tipo 'bool', encontrado '{left_base}'", ctx
            )
        if right_base != "bool":
            self._error(
                f"Operador '{op}' requer tipo 'bool', encontrado '{right_base}'", ctx
            )
        return Type_("bool")
