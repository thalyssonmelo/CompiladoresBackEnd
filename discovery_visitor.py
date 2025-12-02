from utils import *
from gen.LiteScriptVisitor import LiteScriptVisitor
from gen.LiteScriptParser import LiteScriptParser
from antlr4 import ParserRuleContext


class DiscoveryVisitor(LiteScriptVisitor):

    def __init__(self, debug_mode: bool = True):
        super().__init__()
        self.debug_mode = debug_mode
        self.error_count = 0

        # Estruturas para armazenar descobertas
        self.functions: dict[str, FunctionPrototype] = {}
        self.classes: dict[str, ClassDefinition] = {}
        self.has_main = False

    def _error(self, msg, ctx: ParserRuleContext):
        self.error_count += 1
        line = ctx.start.line if hasattr(ctx, "start") else "?"
        column = ctx.start.column if hasattr(ctx, "start") else "?"
        print(f"{RED}[ERRO] {msg} na linha {line}, coluna {column}{RESET}")

    def _debug(self, msg, flag_list=None):
        if flag_list:
            flags = f"{{{','.join(f'{flag}' for flag in flag_list)}}} "
        else:
            flags = ""
        if self.debug_mode:
            print(f"{BLUE}{flags}{msg}{RESET}")

    def visitProg(self, ctx):
        """Visita o programa principal"""
        self._debug("Iniciando descoberta de funções e classes")
        self.visit(ctx.statBlock())

        # Verifica se existe função main
        if "main" not in self.functions:
            self._error("Função 'main' não encontrada", ctx)
        else:
            # Verifica se main não tem parâmetros
            if len(self.functions["main"].params) > 0:
                self._error("Função 'main' não deve ter parâmetros", ctx)
            else:
                self.has_main = True
                self._debug("Função 'main' encontrada com protótipo correto")

        # Resumo da descoberta
        self._debug(f"Total de funções encontradas: {len(self.functions)}")
        self._debug(f"Total de classes encontradas: {len(self.classes)}")

        return self.error_count == 0

    def visitStatBlock(self, ctx):
        """Visita bloco de statements"""
        # Visita todos os statements
        for stat in ctx.stat():
            self.visit(stat)

        # Visita o statement final se existir
        if ctx.finalStat():
            self.visit(ctx.finalStat())

    def visitStat(self, ctx):
        """Visita um statement"""
        if ctx.funcDecl():
            self.visit(ctx.funcDecl())
        elif ctx.classDecl():
            self.visit(ctx.classDecl())

    def visitFinalStat(self, ctx):
        """Visita um statement final"""
        if ctx.funcDecl():
            self.visit(ctx.funcDecl())
        elif ctx.classDecl():
            self.visit(ctx.classDecl())

    def visitFuncDecl(self, ctx):
        """Visita declaração de função e extrai o protótipo"""
        # Extrai o nome da função
        func_name = ctx.ID().getText()

        # Verifica duplicação
        if func_name in self.functions:
            self._error(f"Função '{func_name}' já foi declarada", ctx)
            return
        if func_name in self.classes:
            self._error(f"Função '{func_name}' conflita com nome de classe", ctx)
            return

        # Extrai o tipo de retorno
        func_type_ctx = ctx.funcType()
        return_type, is_array, array_dims = self._extract_type(func_type_ctx)
        if is_array:
            self._error(f"Função '{func_name}' não pode retornar vetor", ctx)

        # Extrai os parâmetros
        params = []
        if ctx.paramList():
            params = self._extract_param_list(ctx.paramList())

        # Cria o protótipo da função
        func_proto = FunctionPrototype(func_name, return_type, params)
        self.functions[func_name] = func_proto

        self._debug(f"Função descoberta: {func_proto}")

    def visitClassDecl(self, ctx):
        """Visita declaração de classe"""
        # Extrai o nome da classe
        class_name = ctx.ID().getText()

        # Verifica duplicação
        if class_name in self.classes:
            self._error(f"Classe '{class_name}' já foi declarada", ctx)
            return
        if class_name in self.functions:
            self._error(f"Classe '{class_name}' conflita com nome de função", ctx)
            return

        # Cria a definição da classe
        class_def = ClassDefinition(class_name)

        # Extrai atributos
        for attr_ctx in ctx.classAttr():
            attr = self._extract_class_attr(attr_ctx)
            if attr.name in class_def.attributes:
                self._error(
                    f"Atributo '{attr.name}' já declarado na classe '{class_name}'",
                    attr_ctx,
                )
            else:
                class_def.add_attribute(attr)

        # Extrai construtor
        constructor_ctx = ctx.classConstructor()
        constructor = self._extract_constructor(constructor_ctx, class_name)
        class_def.set_constructor(constructor)

        # Extrai métodos
        for method_ctx in ctx.classMethod():
            method = self._extract_method(method_ctx)
            if method.name in class_def.methods:
                self._error(
                    f"Método '{method.name}' já declarado na classe '{class_name}'",
                    method_ctx,
                )
            else:
                class_def.add_method(method)

        self.classes[class_name] = class_def
        self._debug(
            f"Classe descoberta: {class_name} com {len(class_def.attributes)} atributos, {len(class_def.methods)} métodos"
        )

    def _extract_type(self, type_ctx):
        """Extrai informações de tipo (nome, se é array, dimensões)"""
        # Se é FuncTypeContext, pode ter VOID
        if hasattr(type_ctx, "VOID") and type_ctx.VOID():
            return "void", False, []

        # Se é FuncTypeContext com type_, pega o type_
        if hasattr(type_ctx, "type_") and type_ctx.type_():
            type_ctx = type_ctx.type_()

        # Extrai o tipo base (TypeContext)
        if type_ctx.PRIMTYPE():
            base_type = type_ctx.PRIMTYPE().getText()
        else:
            base_type = type_ctx.ID().getText()

        # Verifica se é array
        is_array = type_ctx.vecShape() is not None
        array_dims = []

        if is_array:
            vec_shape_ctx = type_ctx.vecShape()
            # Extrai as dimensões do array
            for i in range(len(vec_shape_ctx.INT())):
                dim = int(vec_shape_ctx.INT(i).getText())
                array_dims.append(dim)

        return base_type, is_array, array_dims

    def _extract_param_list(self, param_list_ctx):
        """Extrai lista de parâmetros"""
        params = []

        # paramList: type ID (',' type ID)*
        types = param_list_ctx.type_()
        ids = param_list_ctx.ID()

        for i in range(len(ids)):
            param_type, is_array, array_dims = self._extract_type(types[i])
            param_name = ids[i].getText()
            param = Parameter(param_type, param_name, is_array, array_dims)
            params.append(param)

        return params

    def _extract_class_attr(self, attr_ctx):
        """Extrai atributo de classe"""
        attr_type, is_array, array_dims = self._extract_type(attr_ctx.type_())
        attr_name = attr_ctx.ID().getText()
        return ClassAttribute(attr_type, attr_name, is_array, array_dims)

    def _extract_constructor(self, constructor_ctx, class_name):
        """Extrai construtor de classe"""
        # Verifica se o nome do construtor é igual ao da classe
        constructor_name = constructor_ctx.ID().getText()
        if constructor_name != class_name:
            self._error(
                f"Nome do construtor '{constructor_name}' deve ser igual ao nome da classe '{class_name}'",
                constructor_ctx,
            )

        # Extrai parâmetros
        params = []
        if constructor_ctx.paramList():
            params = self._extract_param_list(constructor_ctx.paramList())

        # Construtor retorna o tipo da classe, mas o nome é 'constructor'
        return FunctionPrototype("constructor", class_name, params)

    def _extract_method(self, method_ctx):
        """Extrai método de classe"""
        method_name = method_ctx.ID().getText()
        return_type, is_array, array_dims = self._extract_type(method_ctx.funcType())
        if is_array:
            self._error(f"Método '{method_name}' não pode retornar vetor", method_ctx)

        # Extrai parâmetros
        params = []
        if method_ctx.paramList():
            params = self._extract_param_list(method_ctx.paramList())

        return FunctionPrototype(method_name, return_type, params)
