"""
Gerador de código LLVM IR para LiteScript usando llvmlite
Segue as regras da especificação em especificacao.tex.

Foco: tipos primitivos, funções, controle de fluxo, expressões,
declarações e built-ins (print/input). Objetos e vetores podem ser
expandido gradualmente.
"""

from __future__ import annotations
from typing import Dict, Optional, List

from llvmlite import ir
from antlr4 import ParserRuleContext
from gen.LiteScriptVisitor import LiteScriptVisitor
from gen.LiteScriptParser import LiteScriptParser
from utils import Type_, FunctionPrototype, ClassDefinition


# Tipos LLVM
LLVM_INT = ir.IntType(32)
LLVM_BOOL = ir.IntType(1)
LLVM_REAL = ir.DoubleType()
LLVM_STR = ir.IntType(8).as_pointer()  # C-string
LLVM_VOID = ir.VoidType()


class CodeGenError(Exception):
    pass


class CodeGenerator(LiteScriptVisitor):
    def __init__(
        self,
        functions: Dict[str, FunctionPrototype],
        classes: Dict[str, ClassDefinition],
        debug_mode: bool = False,
    ):
        super().__init__()
        self.debug_mode = debug_mode
        self.functions = functions
        self.classes = classes

        self.module = ir.Module(name="LiteScriptModule")
        self.builder: Optional[ir.IRBuilder] = None
        self.function: Optional[ir.Function] = None
        self.var_scopes: List[Dict[str, ir.Value]] = []
        self.loop_stack: List[tuple] = []  # (continue_bb, break_bb)
        self.class_types: Dict[str, ir.Type] = {}  # nome -> struct type
        self.var_types: Dict[str, str] = {}  # nome_var -> nome_classe

        self._declare_builtins()
        self._declare_class_types()

    def _debug(self, msg: str):
        if self.debug_mode:
            print(f"[CodeGen] {msg}")

    def _process_escape_sequences(self, s: str) -> str:
        """Processa sequências de escape em strings"""
        # Mapear sequências de escape comuns
        escape_map = {
            "\\n": "\n",  # nova linha
            "\\t": "\t",  # tab
            "\\r": "\r",  # retorno de carro
            "\\b": "\b",  # backspace
            "\\f": "\f",  # form feed
            "\\v": "\v",  # tab vertical
            "\\\\": "\\",  # barra invertida
            '\\"': '"',  # aspas duplas
            "\\'": "'",  # aspas simples
            "\\0": "\0",  # null
        }

        result = s
        for escape, char in escape_map.items():
            result = result.replace(escape, char)

        return result

    def _push_scope(self):
        self.var_scopes.append({})

    def _pop_scope(self):
        self.var_scopes.pop()

    def _set_var(self, name: str, ptr: ir.Value):
        self.var_scopes[-1][name] = ptr

    def _get_var(self, name: str) -> Optional[ir.Value]:
        for scope in reversed(self.var_scopes):
            if name in scope:
                return scope[name]
        return None

    def _declare_builtins(self):
        # int printf(i8*, ...)
        printf_ty = ir.FunctionType(LLVM_INT, [LLVM_STR], var_arg=True)
        ir.Function(self.module, printf_ty, name="printf")

        # int scanf(i8*, ...)
        scanf_ty = ir.FunctionType(LLVM_INT, [LLVM_STR], var_arg=True)
        ir.Function(self.module, scanf_ty, name="scanf")

        # int sprintf(i8*, i8*, ...) — para formatar em buffer
        sprintf_ty = ir.FunctionType(LLVM_INT, [LLVM_STR, LLVM_STR], var_arg=True)
        ir.Function(self.module, sprintf_ty, name="sprintf")

        # char* strcat(i8*, i8*) — concatenar strings
        strcat_ty = ir.FunctionType(LLVM_STR, [LLVM_STR, LLVM_STR])
        ir.Function(self.module, strcat_ty, name="strcat")

        # char* strcpy(i8*, i8*) — copiar strings
        strcpy_ty = ir.FunctionType(LLVM_STR, [LLVM_STR, LLVM_STR])
        ir.Function(self.module, strcpy_ty, name="strcpy")

        # size_t strlen(i8*) — tamanho da string
        strlen_ty = ir.FunctionType(LLVM_INT, [LLVM_STR])
        ir.Function(self.module, strlen_ty, name="strlen")

        # void* malloc(size_t) — alocar memória
        malloc_ty = ir.FunctionType(LLVM_STR, [LLVM_INT])
        ir.Function(self.module, malloc_ty, name="malloc")

        # char* setlocale(int category, char* locale) — configurar locale
        setlocale_ty = ir.FunctionType(LLVM_STR, [LLVM_INT, LLVM_STR])
        ir.Function(self.module, setlocale_ty, name="setlocale")

        # int _setmode(int fd, int mode) — configurar modo do arquivo (Windows)
        setmode_ty = ir.FunctionType(LLVM_INT, [LLVM_INT, LLVM_INT])
        ir.Function(self.module, setmode_ty, name="_setmode")

        # int _fileno(FILE* stream) — obter file descriptor
        fileno_ty = ir.FunctionType(LLVM_INT, [LLVM_STR])
        ir.Function(self.module, fileno_ty, name="_fileno")

    def _declare_class_types(self):
        """Declara tipos struct para todas as classes"""
        for class_name, class_def in self.classes.items():
            # Criar lista de tipos dos atributos
            attr_types = []
            for attr in class_def.attributes.values():
                attr_types.append(self._lite_to_llvm_type(attr.type))

            # Criar tipo struct
            struct_ty = ir.LiteralStructType(attr_types)
            self.class_types[class_name] = struct_ty
            self._debug(
                f"Classe {class_name} definida como struct com {len(attr_types)} atributos"
            )

    def _lite_to_llvm_type(self, t: Type_, as_function_param: bool = False) -> ir.Type:
        base = t.base_type if isinstance(t, Type_) else t
        # Tipos base
        base_ty = None
        if base == "int":
            base_ty = LLVM_INT
        elif base == "real":
            base_ty = LLVM_REAL
        elif base == "bool":
            base_ty = LLVM_BOOL
        elif base == "str":
            base_ty = LLVM_STR
        elif base == "void":
            return LLVM_VOID
        elif base in self.class_types:
            # Tipo de classe - retornar ponteiro para struct
            return self.class_types[base].as_pointer()
        else:
            base_ty = LLVM_STR  # objetos opacos

        # Vetores: alocar como array (ou ponteiro se for parâmetro)
        if isinstance(t, Type_) and t.is_array and t.array_dims:
            result = base_ty
            for dim in reversed(t.array_dims):
                result = ir.ArrayType(result, dim)
            # Arrays como parâmetros de função são ponteiros
            if as_function_param:
                result = result.as_pointer()
            return result
        return base_ty

    def visitProg(self, ctx: LiteScriptParser.ProgContext):
        # Verificar se temos void main() sem parâmetros - nesse caso, vamos criar wrapper
        has_void_main = False
        if "main" in self.functions:
            proto = self.functions["main"]
            if proto.return_type.base_type == "void" and len(proto.params) == 0:
                has_void_main = True

        # Declarar construtores e métodos de classes
        for class_name, class_def in self.classes.items():
            if class_def.constructor:
                self._declare_constructor(class_name, class_def.constructor)
            for method_name, method in class_def.methods.items():
                self._declare_method(class_name, method_name, method)

        # Declarar funções (main será __litescript_main se void)
        for name, proto in self.functions.items():
            if name == "main" and has_void_main:
                self._declare_function(proto, alt_name="__litescript_main")
            else:
                self._declare_function(proto)

        # Visita nós do programa; funções serão tratadas em visitFuncDecl
        for child in getattr(ctx, "children", []):
            self.visit(child)

        # Criar wrapper C main() se necessário
        if has_void_main:
            self._create_c_main_wrapper()

        return self.module

    def _create_c_main_wrapper(self):
        """Cria função int main() que chama void __litescript_main() e retorna 0"""
        litescript_main = self.module.globals.get("__litescript_main")
        if litescript_main:
            # Criar nova função int main()
            main_ty = ir.FunctionType(LLVM_INT, [])
            c_main = ir.Function(self.module, main_ty, name="main")
            block = c_main.append_basic_block(name="entry")
            builder = ir.IRBuilder(block)

            # Chamar __litescript_main()
            builder.call(litescript_main, [])

            # Retornar 0
            builder.ret(ir.Constant(LLVM_INT, 0))

    def _declare_constructor(self, class_name: str, constructor: FunctionPrototype):
        """Declara construtor: ClassName_constructor retorna ponteiro para struct"""
        struct_ptr_ty = self.class_types[class_name].as_pointer()
        arg_tys = [
            self._lite_to_llvm_type(p.type, as_function_param=True)
            for p in constructor.params
        ]
        func_ty = ir.FunctionType(struct_ptr_ty, arg_tys)
        func_name = f"{class_name}_constructor"
        ir.Function(self.module, func_ty, name=func_name)
        self._debug(f"Construtor declarado: {func_name}")

    def _declare_method(
        self, class_name: str, method_name: str, method: FunctionPrototype
    ):
        """Declara método: ClassName_methodName recebe this como primeiro parâmetro"""
        ret_ty = self._lite_to_llvm_type(method.return_type)
        struct_ptr_ty = self.class_types[class_name].as_pointer()
        arg_tys = [struct_ptr_ty]  # this
        arg_tys.extend(
            [
                self._lite_to_llvm_type(p.type, as_function_param=True)
                for p in method.params
            ]
        )
        func_ty = ir.FunctionType(ret_ty, arg_tys)
        func_name = f"{class_name}_{method_name}"
        ir.Function(self.module, func_ty, name=func_name)
        self._debug(f"Método declarado: {func_name}")

    def _declare_function(
        self, proto: FunctionPrototype, alt_name: Optional[str] = None
    ):
        ret_ty = self._lite_to_llvm_type(proto.return_type)
        arg_tys = [
            self._lite_to_llvm_type(p.type, as_function_param=True)
            for p in proto.params
        ]
        func_ty = ir.FunctionType(ret_ty, arg_tys)
        func_name = alt_name if alt_name else proto.name
        ir.Function(self.module, func_ty, name=func_name)

    def visitFuncDecl(self, ctx: LiteScriptParser.FuncDeclContext):
        name = ctx.ID().getText()
        proto = self.functions[name]

        # Se é main void, usar __litescript_main
        func_name = name
        if (
            name == "main"
            and proto.return_type.base_type == "void"
            and len(proto.params) == 0
        ):
            func_name = "__litescript_main"

        fn = self.module.globals.get(func_name)
        if not isinstance(fn, ir.Function):
            self._declare_function(
                proto, alt_name=func_name if func_name != name else None
            )
            fn = self.module.globals.get(func_name)
        block = fn.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)
        self.function = fn
        self._push_scope()

        # Configurar UTF-8 para a função main
        if name == "main":
            self._setup_utf8_console()

        # parâmetros
        for i, param in enumerate(proto.params):
            # Arrays são passados como ponteiros, não precisam de alloca
            if param.type.is_array:
                # Argumento já é um ponteiro para o array
                self._set_var(param.name, fn.args[i])
            else:
                # Tipos escalares: fazer alloca e store
                llvm_ty = self._lite_to_llvm_type(param.type)
                ptr = self.builder.alloca(llvm_ty, name=param.name)
                self.builder.store(fn.args[i], ptr)
                self._set_var(param.name, ptr)
        # corpo
        self.visit(ctx.statBlock())
        # retorno padrão
        if proto.return_type.base_type == "void":
            if not self.builder.block.is_terminated:
                self.builder.ret_void()
        else:
            if not self.builder.block.is_terminated:
                self.builder.ret(self._default_value(proto.return_type))
        self._pop_scope()
        self.builder = None
        self.function = None
        return None

    def visitClassDecl(self, ctx: LiteScriptParser.ClassDeclContext):
        """Implementa construtor e métodos da classe"""
        class_name = ctx.ID().getText()
        class_def = self.classes[class_name]

        # Implementar construtor
        if ctx.classConstructor():
            self.visitClassConstructor(ctx.classConstructor(), class_name, class_def)

        # Implementar métodos
        for method_ctx in ctx.classMethod():
            self.visitClassMethod(method_ctx, class_name, class_def)

        return None

    def visitClassConstructor(
        self, ctx: LiteScriptParser.ClassConstructorContext, class_name: str, class_def
    ):
        """Implementa o construtor da classe"""
        func_name = f"{class_name}_constructor"
        fn = self.module.globals.get(func_name)

        block = fn.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)
        self.function = fn
        self._push_scope()

        # Alocar memória para o objeto com malloc
        struct_ty = self.class_types[class_name]
        # Calcular tamanho: 8 bytes por atributo (aproximação para ponteiros/int64)
        num_attrs = len(class_def.attributes)
        size = max(num_attrs * 8, 16)  # Mínimo 16 bytes
        malloc_fn = self.module.globals.get("malloc")
        obj_ptr_raw = self.builder.call(malloc_fn, [ir.Constant(LLVM_INT, size)])
        obj_ptr = self.builder.bitcast(obj_ptr_raw, struct_ty.as_pointer())

        # 'this' deve ser uma variável local que aponta para o objeto
        # Fazemos alloca para armazenar o ponteiro do objeto
        this_var = self.builder.alloca(struct_ty.as_pointer(), name="this")
        self.builder.store(obj_ptr, this_var)
        self._set_var("this", this_var)

        # Parâmetros do construtor
        for i, param in enumerate(class_def.constructor.params):
            llvm_ty = self._lite_to_llvm_type(param.type)
            ptr = self.builder.alloca(llvm_ty, name=param.name)
            self.builder.store(fn.args[i], ptr)
            self._set_var(param.name, ptr)

        # Corpo do construtor
        self.visit(ctx.statBlock())

        # Retornar ponteiro para o objeto criado
        if not self.builder.block.is_terminated:
            self.builder.ret(obj_ptr)

        self._pop_scope()
        self.builder = None
        self.function = None
        return None

    def visitClassMethod(
        self, ctx: LiteScriptParser.ClassMethodContext, class_name: str, class_def
    ):
        """Implementa um método da classe"""
        method_name = ctx.ID().getText()
        method = class_def.methods[method_name]
        func_name = f"{class_name}_{method_name}"
        fn = self.module.globals.get(func_name)

        block = fn.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(block)
        self.function = fn
        self._push_scope()

        # Primeiro argumento é 'this' - precisa ser armazenado em variável local
        struct_ty = self.class_types[class_name]
        this_var = self.builder.alloca(struct_ty.as_pointer(), name="this")
        self.builder.store(fn.args[0], this_var)
        self._set_var("this", this_var)

        # Parâmetros do método (a partir do índice 1)
        for i, param in enumerate(method.params):
            llvm_ty = self._lite_to_llvm_type(param.type)
            ptr = self.builder.alloca(llvm_ty, name=param.name)
            self.builder.store(fn.args[i + 1], ptr)
            self._set_var(param.name, ptr)

        # Corpo do método
        self.visit(ctx.statBlock())

        # Retorno padrão
        if method.return_type.base_type == "void":
            if not self.builder.block.is_terminated:
                self.builder.ret_void()
        else:
            if not self.builder.block.is_terminated:
                self.builder.ret(self._default_value(method.return_type))

        self._pop_scope()
        self.builder = None
        self.function = None
        return None

    def _default_value(self, t: Type_) -> ir.Value:
        base = t.base_type
        if base == "int":
            return ir.Constant(LLVM_INT, 0)
        if base == "real":
            return ir.Constant(LLVM_REAL, 0.0)
        if base == "bool":
            return ir.Constant(LLVM_BOOL, 0)
        if base == "str":
            # string vazia constante \0 - reutilizar se já existir
            empty_name = ".str.empty"
            if empty_name in self.module.globals:
                gv = self.module.globals[empty_name]
            else:
                arr_ty = ir.ArrayType(ir.IntType(8), 1)
                gv = ir.GlobalVariable(self.module, arr_ty, name=empty_name)
                gv.linkage = "internal"
                gv.global_constant = True
                gv.initializer = ir.Constant(arr_ty, bytearray(b"\x00"))
                gv.align = 1
            return self.builder.bitcast(gv, LLVM_STR)
        return ir.Constant(LLVM_STR, None)

    def visitStatBlock(self, ctx: LiteScriptParser.StatBlockContext):
        # Visitar apenas stat e finalStat, não tokens
        if ctx.stat():
            for stat_ctx in ctx.stat():
                self.visit(stat_ctx)
        if ctx.finalStat():
            self.visit(ctx.finalStat())
        return None

    def visitFinalStat(self, ctx: LiteScriptParser.FinalStatContext):
        # Percorrer todos os filhos que são regras de parser (não tokens)
        for child in ctx.children:
            if isinstance(child, ParserRuleContext):
                self.visit(child)
        return None

    def visitVarDecl(self, ctx: LiteScriptParser.VarDeclContext):
        var_type = self._extract_type(ctx.type_())
        name = ctx.ID().getText()
        llvm_ty = self._lite_to_llvm_type(var_type)
        ptr = self.builder.alloca(llvm_ty, name=name)
        self._set_var(name, ptr)

        # Se é tipo de classe, registrar
        if var_type.base_type in self.classes:
            self.var_types[name] = var_type.base_type

        if ctx.expr():
            val = self.visit(ctx.expr())
            if not var_type.is_array:
                # Fazer bitcast se necessário (para null, por exemplo)
                if val.type != ptr.type.pointee:
                    if isinstance(val.type, ir.PointerType) and isinstance(
                        ptr.type.pointee, ir.PointerType
                    ):
                        val = self.builder.bitcast(val, ptr.type.pointee)
                self.builder.store(val, ptr)
        elif ctx.vecInst():
            # Inicialização de vetor com valores
            self._init_array_from_vecinst(ptr, ctx.vecInst(), var_type)
        else:
            if not var_type.is_array:
                self.builder.store(self._default_value(var_type), ptr)
        return None

    def visitVarListDecl(self, ctx: LiteScriptParser.VarListDeclContext):
        var_type = self._extract_type(ctx.type_())
        llvm_ty = self._lite_to_llvm_type(var_type)
        for id_tok in ctx.ID():
            name = id_tok.getText()
            ptr = self.builder.alloca(llvm_ty, name=name)
            self._set_var(name, ptr)
            self.builder.store(self._default_value(var_type), ptr)
        return None

    def visitConstDecl(self, ctx: LiteScriptParser.ConstDeclContext):
        const_type = self._extract_type(ctx.type_())
        name = ctx.ID().getText()
        llvm_ty = self._lite_to_llvm_type(const_type)
        ptr = self.builder.alloca(llvm_ty, name=name)
        self._set_var(name, ptr)

        # Se é tipo de classe, registrar
        if const_type.base_type in self.classes:
            self.var_types[name] = const_type.base_type

        if ctx.expr():
            val = self.visit(ctx.expr())
            if not const_type.is_array:
                self.builder.store(val, ptr)
        elif ctx.vecInst():
            # Inicialização de vetor constante
            self._init_array_from_vecinst(ptr, ctx.vecInst(), const_type)
        else:
            if not const_type.is_array:
                self.builder.store(self._default_value(const_type), ptr)
        return None

    # Expressões
    def visitIntExpr(self, ctx: LiteScriptParser.IntExprContext):
        return ir.Constant(LLVM_INT, int(ctx.INT().getText()))

    def visitRealExpr(self, ctx: LiteScriptParser.RealExprContext):
        return ir.Constant(LLVM_REAL, float(ctx.REAL().getText()))

    def visitBoolExpr(self, ctx: LiteScriptParser.BoolExprContext):
        txt = ctx.getText().lower()
        return ir.Constant(LLVM_BOOL, 1 if txt == "true" else 0)

    def visitStrExpr(self, ctx: LiteScriptParser.StrExprContext):
        s = ctx.STR().getText()
        if s.startswith('"') and s.endswith('"'):
            s = s[1:-1]
        # Processar sequências de escape
        s = self._process_escape_sequences(s)
        name = f".str.{abs(hash(s))}"
        existing = self.module.globals.get(name)
        if existing is not None:
            return self.builder.bitcast(existing, LLVM_STR)
        data = bytearray(s.encode("utf-8") + b"\x00")
        arr_ty = ir.ArrayType(ir.IntType(8), len(data))
        gv = ir.GlobalVariable(self.module, arr_ty, name=name)
        gv.linkage = "internal"
        gv.global_constant = True
        gv.initializer = ir.Constant(arr_ty, data)
        gv.align = 1
        return self.builder.bitcast(gv, LLVM_STR)

    def visitParensExpr(self, ctx: LiteScriptParser.ParensExprContext):
        result = self.visit(ctx.expr())
        self._debug(f"visitParensExpr: {ctx.getText()} -> {result}")
        return result

    def visitVarConstExpr(self, ctx: LiteScriptParser.VarConstExprContext):
        access = ctx.varConstAccess()

        # varConstAccess pode ser: ID | vecAccess
        if access.ID():
            # Acesso simples a variável
            name = access.ID().getText()
            ptr = self._get_var(name)
            if not ptr:
                self._debug(f"Variável '{name}' não encontrada")
                return ir.Constant(LLVM_INT, 0)
            loaded = self.builder.load(ptr)
            self._debug(f"Carregou variável '{name}': {loaded}")
            return loaded
        elif access.vecAccess():
            # Acesso a vetor
            vec_access = access.vecAccess()
            name = vec_access.ID().getText()
            ptr = self._get_var(name)
            if not ptr:
                return ir.Constant(LLVM_INT, 0)

            indices = [ir.Constant(LLVM_INT, 0)]  # primeiro índice para GEP
            for expr_ctx in vec_access.expr():
                idx = self.visit(expr_ctx)
                indices.append(idx)
            elem_ptr = self.builder.gep(ptr, indices, name=f"{name}.elem")
            return self.builder.load(elem_ptr)
        self._debug(f"visitVarConstExpr retornou None para: {ctx.getText()}")
        return ir.Constant(LLVM_INT, 0)

    def visitNullExpr(self, ctx: LiteScriptParser.NullExprContext):
        """null - retornar ponteiro nulo"""
        # Retornar um ponteiro nulo genérico (i8* null)
        # Será feito bitcast conforme necessário
        return ir.Constant(ir.PointerType(ir.IntType(8)), None)

    def visitNewExpr(self, ctx: LiteScriptParser.NewExprContext):
        """new ClassName(args) - chamar construtor"""
        new_obj_ctx = ctx.newObject()
        class_name = new_obj_ctx.ID().getText()
        constructor_fn = self.module.globals.get(f"{class_name}_constructor")

        args = []
        if new_obj_ctx.argList():
            for expr_ctx in new_obj_ctx.argList().expr():
                args.append(self.visit(expr_ctx))

        # Chamar construtor que retorna ponteiro para objeto
        obj_ptr = self.builder.call(constructor_fn, args)
        return obj_ptr

    def visitAttrExpr(self, ctx: LiteScriptParser.AttrExprContext):
        """obj.attr - acessar atributo de objeto"""
        attr_access_ctx = ctx.attrAccess()
        # attrAccess: varConstAccess ('.' varConstAccess)+
        accesses = attr_access_ctx.varConstAccess()

        # Primeiro acesso é o objeto (carregar o ponteiro do objeto)
        obj_name = accesses[0].ID().getText()
        obj_var = self._get_var(obj_name)
        obj_ptr = self.builder.load(obj_var)

        # Segundo acesso é o atributo
        attr_name = accesses[1].ID().getText()

        # Descobrir índice do atributo na classe
        # Precisamos saber o tipo da classe do objeto
        # Por simplicidade, vamos inferir pelo nome ou armazenar metadata
        # Por ora, vamos assumir que podemos descobrir a classe
        class_name = self._get_class_of_var(obj_name)
        if class_name:
            class_def = self.classes[class_name]
            attr_index = list(class_def.attributes.keys()).index(attr_name)

            # GEP para obter ponteiro ao atributo
            attr_ptr = self.builder.gep(
                obj_ptr, [ir.Constant(LLVM_INT, 0), ir.Constant(LLVM_INT, attr_index)]
            )
            return self.builder.load(attr_ptr)

        return ir.Constant(LLVM_INT, 0)

    def visitMethodExpr(self, ctx: LiteScriptParser.MethodExprContext):
        """obj.method(args) - chamar método"""
        method_call_ctx = ctx.methodCall()
        # methodCall: varConstAccess ('.' varConstAccess)* '.' ID '(' argList? ')'
        accesses = method_call_ctx.varConstAccess()
        method_name = method_call_ctx.ID().getText()

        # Primeiro acesso é o objeto (carregar o ponteiro do objeto)
        obj_name = accesses[0].ID().getText()
        obj_var = self._get_var(obj_name)
        obj_ptr = self.builder.load(obj_var)

        # Descobrir classe do objeto
        class_name = self._get_class_of_var(obj_name)
        if class_name:
            method_fn = self.module.globals.get(f"{class_name}_{method_name}")

            # Argumentos: this + argumentos do método
            args = [obj_ptr]
            if method_call_ctx.argList():
                for expr_ctx in method_call_ctx.argList().expr():
                    args.append(self.visit(expr_ctx))

            return self.builder.call(method_fn, args)

        return ir.Constant(LLVM_INT, 0)

    def visitThisAttrExpr(self, ctx: LiteScriptParser.ThisAttrExprContext):
        """this.attr - acessar atributo via this"""
        this_attr_ctx = ctx.thisAttrAccess()
        # thisAttrAccess: THIS ('.' varConstAccess)+
        accesses = this_attr_ctx.varConstAccess()

        # Primeiro acesso - pode ser ID ou vecAccess
        first_access = accesses[0]
        if first_access.ID():
            attr_name = first_access.ID().getText()
        elif first_access.vecAccess():
            vec_access = first_access.vecAccess()
            attr_name = vec_access.ID().getText()
        else:
            return ir.Constant(LLVM_INT, 0)

        # Obter ponteiro de this (carregar o valor, pois this é uma variável que contém um ponteiro)
        this_var = self._get_var("this")
        this_ptr = self.builder.load(this_var)

        # Descobrir classe atual (pelo nome da função)
        class_name = self._get_current_class()
        if class_name:
            class_def = self.classes[class_name]
            attr_index = list(class_def.attributes.keys()).index(attr_name)

            # GEP para obter ponteiro ao atributo
            attr_ptr = self.builder.gep(
                this_ptr, [ir.Constant(LLVM_INT, 0), ir.Constant(LLVM_INT, attr_index)]
            )

            # Se é vecAccess, precisamos calcular índices do array
            if first_access.vecAccess():
                vec_access = first_access.vecAccess()
                # Para arrays, o ponteiro já está correto, precisamos apenas indexar
                indices = [ir.Constant(LLVM_INT, 0)]
                for expr_ctx in vec_access.expr():
                    idx = self.visit(expr_ctx)
                    indices.append(idx)
                elem_ptr = self.builder.gep(attr_ptr, indices)
                attr_ptr = elem_ptr

            return self.builder.load(attr_ptr)

        return ir.Constant(LLVM_INT, 0)

    def visitMethodCall(self, ctx: LiteScriptParser.MethodCallContext):
        """obj.method(args) - statement de chamada de método"""
        # Reutilizar a lógica de visitMethodExpr
        # Criar um contexto temporário que simula MethodExprContext
        # Mas como é um statement, só precisamos executar
        accesses = ctx.varConstAccess()
        method_name = ctx.ID().getText()

        # Primeiro acesso é o objeto (carregar o ponteiro do objeto)
        obj_name = accesses[0].ID().getText()
        obj_var = self._get_var(obj_name)
        obj_ptr = self.builder.load(obj_var)

        # Descobrir classe do objeto
        class_name = self._get_class_of_var(obj_name)
        if class_name:
            method_fn = self.module.globals.get(f"{class_name}_{method_name}")

            # Argumentos: this + argumentos do método
            args = [obj_ptr]
            if ctx.argList():
                for expr_ctx in ctx.argList().expr():
                    args.append(self.visit(expr_ctx))

            self.builder.call(method_fn, args)

        return None

    def visitThisMethodCall(self, ctx: LiteScriptParser.ThisMethodCallContext):
        """this.method(args) - statement de chamada de método via this"""
        method_name = ctx.ID().getText()

        # Obter ponteiro de this (carregar o valor)
        this_var = self._get_var("this")
        this_ptr = self.builder.load(this_var)

        # Descobrir classe atual
        class_name = self._get_current_class()
        if class_name:
            method_fn = self.module.globals.get(f"{class_name}_{method_name}")

            # Argumentos: this + argumentos do método
            args = [this_ptr]
            if ctx.argList():
                for expr_ctx in ctx.argList().expr():
                    args.append(self.visit(expr_ctx))

            self.builder.call(method_fn, args)

        return None

    def visitThisMethodExpr(self, ctx: LiteScriptParser.ThisMethodExprContext):
        """this.method(args) - chamar método via this"""
        this_method_ctx = ctx.thisMethodCall()
        method_name = this_method_ctx.ID().getText()

        # Obter ponteiro de this (carregar o valor)
        this_var = self._get_var("this")
        this_ptr = self.builder.load(this_var)

        # Descobrir classe atual
        class_name = self._get_current_class()
        if class_name:
            method_fn = self.module.globals.get(f"{class_name}_{method_name}")

            # Argumentos: this + argumentos do método
            args = [this_ptr]
            if this_method_ctx.argList():
                for expr_ctx in this_method_ctx.argList().expr():
                    args.append(self.visit(expr_ctx))

            return self.builder.call(method_fn, args)

        return ir.Constant(LLVM_INT, 0)

    def _get_class_of_var(self, var_name: str) -> Optional[str]:
        """Retorna nome da classe de uma variável"""
        return self.var_types.get(var_name)

    def _get_current_class(self) -> Optional[str]:
        """Retorna nome da classe atual (se estivermos em método/construtor)"""
        if self.function:
            func_name = self.function.name
            # Nomes de métodos são ClassName_methodName
            if "_" in func_name:
                parts = func_name.split("_", 1)
                if parts[0] in self.classes:
                    return parts[0]
        return None

    def visitAddExpr(self, ctx: LiteScriptParser.AddExprContext):
        left = self.visit(ctx.expr(0))
        right = self.visit(ctx.expr(1))
        op = ctx.ADDOP().getText()
        self._debug(f"visitAddExpr: {left} {op} {right}")

        # Concatenação de strings (apenas para +)
        if (
            op == "+"
            and isinstance(left.type, ir.PointerType)
            and isinstance(right.type, ir.PointerType)
        ):
            # Concatenar strings: alocar buffer, copiar left, concatenar right
            strlen_fn = self.module.globals.get("strlen")
            strcpy_fn = self.module.globals.get("strcpy")
            strcat_fn = self.module.globals.get("strcat")

            # Calcular tamanho necessário: strlen(left) + strlen(right) + 1
            left_len = self.builder.call(strlen_fn, [left])
            right_len = self.builder.call(strlen_fn, [right])
            total_len = self.builder.add(left_len, right_len)
            total_len = self.builder.add(
                total_len, ir.Constant(LLVM_INT, 1)
            )  # +1 para \0

            # Alocar buffer (usar tamanho fixo por simplicidade: 512 bytes)
            buf_arr_ty = ir.ArrayType(ir.IntType(8), 512)
            buf = self.builder.alloca(buf_arr_ty, name="str_concat_buf")
            buf_ptr = self.builder.bitcast(buf, LLVM_STR)

            # Copiar left e concatenar right
            self.builder.call(strcpy_fn, [buf_ptr, left])
            result = self.builder.call(strcat_fn, [buf_ptr, right])
            return result

        if isinstance(left.type, ir.DoubleType) or isinstance(
            right.type, ir.DoubleType
        ):
            l = self._to_real(left)
            r = self._to_real(right)
            result = self.builder.fadd(l, r) if op == "+" else self.builder.fsub(l, r)
            self._debug(f"  AddExpr result (float): {result}")
            return result
        else:
            if left.type == LLVM_INT and right.type == LLVM_INT:
                result = (
                    self.builder.add(left, right)
                    if op == "+"
                    else self.builder.sub(left, right)
                )
                self._debug(f"  AddExpr result (int): {result}")
                return result
        raise CodeGenError("Operação +/− não suportada para tipos dados")

    def visitMulExpr(self, ctx: LiteScriptParser.MulExprContext):
        left_ctx = ctx.expr(0)
        right_ctx = ctx.expr(1)
        self._debug(
            f"visitMulExpr: left={left_ctx.getText()}, right={right_ctx.getText()}"
        )
        try:
            left = self.visit(left_ctx)
            self._debug(f"  left result: {left}")
        except Exception as e:
            self._debug(f"  left ERROR: {e}")
            raise
        try:
            right = self.visit(right_ctx)
            self._debug(f"  right result: {right}")
        except Exception as e:
            self._debug(f"  right ERROR: {e}")
            raise
        if left is None or right is None:
            raise CodeGenError(f"Operação * retornou None: left={left}, right={right}")
        op = ctx.MULOP().getText()
        if isinstance(left.type, ir.DoubleType) or isinstance(
            right.type, ir.DoubleType
        ):
            l = self._to_real(left)
            r = self._to_real(right)
            if op == "*":
                return self.builder.fmul(l, r)
            elif op == "/":
                return self.builder.fdiv(l, r)
        else:
            if op == "*":
                return self.builder.mul(left, right)
            elif op == "/":
                return self.builder.sdiv(left, right)
            elif op == "%":
                return self.builder.srem(left, right)
        return left

    def visitExpExpr(self, ctx: LiteScriptParser.ExpExprContext):
        base = self.visit(ctx.expr(0))
        exp = self.visit(ctx.expr(1))

        result_ptr = self.builder.alloca(LLVM_INT, name="pow_result")
        self.builder.store(ir.Constant(LLVM_INT, 1), result_ptr)

        i_ptr = self.builder.alloca(LLVM_INT, name="pow_i")
        self.builder.store(ir.Constant(LLVM_INT, 0), i_ptr)

        cond_bb = self.function.append_basic_block("pow.cond")
        body_bb = self.function.append_basic_block("pow.body")
        end_bb = self.function.append_basic_block("pow.end")

        self.builder.branch(cond_bb)
        self.builder.position_at_end(cond_bb)
        i_val = self.builder.load(i_ptr)
        cond = self.builder.icmp_signed("<", i_val, exp)
        self.builder.cbranch(cond, body_bb, end_bb)

        self.builder.position_at_end(body_bb)
        cur = self.builder.load(result_ptr)
        new_val = self.builder.mul(cur, base)
        self.builder.store(new_val, result_ptr)
        new_i = self.builder.add(i_val, ir.Constant(LLVM_INT, 1))
        self.builder.store(new_i, i_ptr)
        self.builder.branch(cond_bb)

        self.builder.position_at_end(end_bb)
        return self.builder.load(result_ptr)

    def visitRelExpr(self, ctx: LiteScriptParser.RelExprContext):
        left = self.visit(ctx.expr(0))
        right = self.visit(ctx.expr(1))
        op = ctx.RELOP().getText()
        if isinstance(left.type, ir.DoubleType) or isinstance(
            right.type, ir.DoubleType
        ):
            l = self._to_real(left)
            r = self._to_real(right)
            table = {"==": "==", "!=": "!=", "<": "<", "<=": "<=", ">": ">", ">=": ">="}
            return self.builder.fcmp_ordered(table[op], l, r)
        else:
            table = {"==": "==", "!=": "!=", "<": "<", "<=": "<=", ">": ">", ">=": ">="}
            return self.builder.icmp_signed(table[op], left, right)

    # Alias para gramática com sufixo OpExpr
    def visitRelOpExpr(self, ctx):
        return self.visitRelExpr(ctx)

    def visitLogicExpr(self, ctx: LiteScriptParser.LogicExprContext):
        left = self.visit(ctx.expr(0))
        op = ctx.LOGICOP().getText()
        if op == "&&":
            # left && right: se left é false, resultado é false; senão avalia right
            left_bb = self.builder.block
            right_bb = self.function.append_basic_block("logic_right")
            end_bb = self.function.append_basic_block("logic_end")
            self.builder.cbranch(left, right_bb, end_bb)

            self.builder.position_at_end(right_bb)
            right = self.visit(ctx.expr(1))
            right_end_bb = self.builder.block  # bloco após avaliar right
            self.builder.branch(end_bb)

            self.builder.position_at_end(end_bb)
            phi = self.builder.phi(LLVM_BOOL)
            phi.add_incoming(ir.Constant(LLVM_BOOL, 0), left_bb)  # false de left
            phi.add_incoming(right, right_end_bb)  # resultado de right
            return phi
        else:  # ||
            # left || right: se left é true, resultado é true; senão avalia right
            left_bb = self.builder.block
            right_bb = self.function.append_basic_block("logic_right")
            end_bb = self.function.append_basic_block("logic_end")
            self.builder.cbranch(left, end_bb, right_bb)

            self.builder.position_at_end(right_bb)
            right = self.visit(ctx.expr(1))
            right_end_bb = self.builder.block  # bloco após avaliar right
            self.builder.branch(end_bb)

            self.builder.position_at_end(end_bb)
            phi = self.builder.phi(LLVM_BOOL)
            phi.add_incoming(ir.Constant(LLVM_BOOL, 1), left_bb)  # true de left
            phi.add_incoming(right, right_end_bb)  # resultado de right
            return phi

    def visitUnaryExpr(self, ctx: LiteScriptParser.UnaryExprContext):
        op = ctx.UNARYOP().getText()
        val = self.visit(ctx.expr())
        if op == "!":
            return self.builder.icmp_unsigned("==", val, ir.Constant(LLVM_BOOL, 0))
        if op == "+":
            return val
        if op == "-":
            if isinstance(val.type, ir.DoubleType):
                return self.builder.fsub(ir.Constant(LLVM_REAL, 0.0), val)
            else:
                return self.builder.sub(ir.Constant(LLVM_INT, 0), val)
        raise CodeGenError("Operador unário não suportado")

    # Aliases para nomes da gramática com sufixo OpExpr
    def visitAddOpExpr(self, ctx):
        return self.visitAddExpr(ctx)

    def visitMulOpExpr(self, ctx):
        return self.visitMulExpr(ctx)

    def visitExpOpExpr(self, ctx):
        return self.visitExpExpr(ctx)

    def visitLogicOpExpr(self, ctx):
        return self.visitLogicExpr(ctx)

    def visitUnaryOpExpr(self, ctx):
        # ADDOP expr - unário + ou -
        op = ctx.ADDOP().getText()
        val = self.visit(ctx.expr())
        if op == "+":
            return val
        elif op == "-":
            if isinstance(val.type, ir.DoubleType):
                return self.builder.fsub(ir.Constant(LLVM_REAL, 0.0), val)
            else:
                return self.builder.sub(ir.Constant(LLVM_INT, 0), val)
        raise CodeGenError(f"Operador unário '{op}' não suportado")

    def visitNotOpExpr(self, ctx):
        # NOT expr - similar a unaryOpExpr mas com NOT
        val = self.visit(ctx.expr())
        return self.builder.icmp_unsigned("==", val, ir.Constant(LLVM_BOOL, 0))

    def visitIncOpExpr(self, ctx):
        return self.visit(ctx.incDecStat())

    def visitVarAssign(self, ctx: LiteScriptParser.VarAssignContext):
        access = ctx.varConstAccess()
        op = ctx.ASSIGNOP().getText()
        val = self.visit(ctx.expr())

        # varConstAccess pode ser: ID | vecAccess
        # vecAccess: ID ('[' expr ']')+
        if access.ID():
            # Acesso simples a variável
            name = access.ID().getText()
            ptr = self._get_var(name)

            if op == "=":
                # Verificar se precisamos fazer bitcast (para null, por exemplo)
                if val.type != ptr.type.pointee:
                    self._debug(
                        f"Tipos diferentes: val={val.type}, ptr.pointee={ptr.type.pointee}"
                    )
                    # Tentar fazer bitcast se ambos forem ponteiros
                    if isinstance(val.type, ir.PointerType) and isinstance(
                        ptr.type.pointee, ir.PointerType
                    ):
                        self._debug(
                            f"Fazendo bitcast de {val.type} para {ptr.type.pointee}"
                        )
                        val = self.builder.bitcast(val, ptr.type.pointee)
                    elif str(val.type) == "i8*" and "i8*" not in str(ptr.type.pointee):
                        # Caso especial: null (i8*) para qualquer ponteiro
                        self._debug(
                            f"Caso especial null: bitcast de i8* para {ptr.type.pointee}"
                        )
                        val = self.builder.bitcast(val, ptr.type.pointee)
                self.builder.store(val, ptr)
            else:
                old_val = self.builder.load(ptr)
                new_val = self._apply_compound_op(old_val, val, op)
                self.builder.store(new_val, ptr)
        elif access.vecAccess():
            # Acesso a vetor
            vec_access = access.vecAccess()
            name = vec_access.ID().getText()
            ptr = self._get_var(name)

            indices = [ir.Constant(LLVM_INT, 0)]
            for expr_ctx in vec_access.expr():
                idx = self.visit(expr_ctx)
                indices.append(idx)
            elem_ptr = self.builder.gep(ptr, indices, name=f"{name}.elem")

            if op == "=":
                self.builder.store(val, elem_ptr)
            else:
                old_val = self.builder.load(elem_ptr)
                new_val = self._apply_compound_op(old_val, val, op)
                self.builder.store(new_val, elem_ptr)
        return None

    def visitAttrAssign(self, ctx: LiteScriptParser.AttrAssignContext):
        """obj.attr = valor"""
        attr_access_ctx = ctx.attrAccess()
        op = ctx.ASSIGNOP().getText()
        val = self.visit(ctx.expr())

        # attrAccess: varConstAccess ('.' varConstAccess)+
        accesses = attr_access_ctx.varConstAccess()

        # Primeiro acesso é o objeto (carregar o ponteiro do objeto)
        obj_name = accesses[0].ID().getText()
        obj_var = self._get_var(obj_name)
        obj_ptr = self.builder.load(obj_var)

        # Segundo acesso é o atributo
        attr_name = accesses[1].ID().getText()

        # Descobrir classe e índice do atributo
        class_name = self._get_class_of_var(obj_name)
        if class_name:
            class_def = self.classes[class_name]
            attr_index = list(class_def.attributes.keys()).index(attr_name)

            # GEP para obter ponteiro ao atributo
            attr_ptr = self.builder.gep(
                obj_ptr, [ir.Constant(LLVM_INT, 0), ir.Constant(LLVM_INT, attr_index)]
            )

            if op == "=":
                self.builder.store(val, attr_ptr)
            else:
                old_val = self.builder.load(attr_ptr)
                new_val = self._apply_compound_op(old_val, val, op)
                self.builder.store(new_val, attr_ptr)

        return None

    def visitThisAttrAssign(self, ctx: LiteScriptParser.ThisAttrAssignContext):
        """this.attr = valor ou this.attr[i] = valor"""
        this_attr_ctx = ctx.thisAttrAccess()
        op = ctx.ASSIGNOP().getText()
        val = self.visit(ctx.expr())

        # thisAttrAccess: THIS ('.' varConstAccess)+
        accesses = this_attr_ctx.varConstAccess()

        # Primeiro acesso - pode ser ID ou vecAccess
        first_access = accesses[0]
        attr_name = None
        if first_access.ID():
            # Acesso simples: this.attr
            attr_name = first_access.ID().getText()
        elif first_access.vecAccess():
            # Acesso a array: this.attr[i][j]
            vec_access = first_access.vecAccess()
            attr_name = vec_access.ID().getText()

        if not attr_name:
            self._debug(
                f"ERRO: não conseguiu extrair attr_name de {first_access.getText()}"
            )
            return None

        # Obter ponteiro de this (carregar o valor)
        this_var = self._get_var("this")
        this_ptr = self.builder.load(this_var)

        # Descobrir classe atual
        class_name = self._get_current_class()
        if class_name:
            class_def = self.classes[class_name]
            attr_index = list(class_def.attributes.keys()).index(attr_name)

            # GEP para obter ponteiro ao atributo
            attr_ptr = self.builder.gep(
                this_ptr, [ir.Constant(LLVM_INT, 0), ir.Constant(LLVM_INT, attr_index)]
            )

            # Se é vecAccess, precisamos calcular índices do array
            if first_access.vecAccess():
                vec_access = first_access.vecAccess()
                # Para arrays, o ponteiro já está correto, precisamos apenas indexar
                indices = [ir.Constant(LLVM_INT, 0)]
                for expr_ctx in vec_access.expr():
                    idx = self.visit(expr_ctx)
                    indices.append(idx)
                elem_ptr = self.builder.gep(attr_ptr, indices)
                attr_ptr = elem_ptr

            if op == "=":
                self.builder.store(val, attr_ptr)
            else:
                old_val = self.builder.load(attr_ptr)
                new_val = self._apply_compound_op(old_val, val, op)
                self.builder.store(new_val, attr_ptr)

        return None

    def _apply_compound_op(self, left: ir.Value, right: ir.Value, op: str) -> ir.Value:
        if op == "+=":
            return (
                self.builder.add(left, right)
                if left.type == LLVM_INT
                else self.builder.fadd(left, right)
            )
        elif op == "-=":
            return (
                self.builder.sub(left, right)
                if left.type == LLVM_INT
                else self.builder.fsub(left, right)
            )
        elif op == "*=":
            return (
                self.builder.mul(left, right)
                if left.type == LLVM_INT
                else self.builder.fmul(left, right)
            )
        elif op == "/=":
            return (
                self.builder.sdiv(left, right)
                if left.type == LLVM_INT
                else self.builder.fdiv(left, right)
            )
        elif op == "%=":
            return (
                self.builder.srem(left, right)
                if left.type == LLVM_INT
                else self.builder.frem(left, right)
            )
        elif op == "**=":
            # Exponenciação
            result_ptr = self.builder.alloca(LLVM_INT, name="pow_result")
            self.builder.store(ir.Constant(LLVM_INT, 1), result_ptr)

            i_ptr = self.builder.alloca(LLVM_INT, name="pow_i")
            self.builder.store(ir.Constant(LLVM_INT, 0), i_ptr)

            cond_bb = self.function.append_basic_block("pow.cond")
            body_bb = self.function.append_basic_block("pow.body")
            end_bb = self.function.append_basic_block("pow.end")

            self.builder.branch(cond_bb)
            self.builder.position_at_end(cond_bb)
            i_val = self.builder.load(i_ptr)
            cond = self.builder.icmp_signed("<", i_val, right)
            self.builder.cbranch(cond, body_bb, end_bb)

            self.builder.position_at_end(body_bb)
            cur = self.builder.load(result_ptr)
            new_val = self.builder.mul(cur, left)
            self.builder.store(new_val, result_ptr)
            new_i = self.builder.add(i_val, ir.Constant(LLVM_INT, 1))
            self.builder.store(new_i, i_ptr)
            self.builder.branch(cond_bb)

            self.builder.position_at_end(end_bb)
            return self.builder.load(result_ptr)
        elif op == "&&=":
            return self.builder.and_(left, right)
        elif op == "||=":
            return self.builder.or_(left, right)
        return left

    def visitIncStat(self, ctx: LiteScriptParser.IncStatContext):
        name = ctx.ID().getText()
        ptr = self._get_var(name)
        old_val = self.builder.load(ptr)
        one = (
            ir.Constant(old_val.type, 1)
            if old_val.type == LLVM_INT
            else ir.Constant(old_val.type, 1.0)
        )
        new_val = (
            self.builder.add(old_val, one)
            if old_val.type == LLVM_INT
            else self.builder.fadd(old_val, one)
        )
        self.builder.store(new_val, ptr)
        return None

    def visitDecStat(self, ctx: LiteScriptParser.DecStatContext):
        name = ctx.ID().getText()
        ptr = self._get_var(name)
        old_val = self.builder.load(ptr)
        one = (
            ir.Constant(old_val.type, 1)
            if old_val.type == LLVM_INT
            else ir.Constant(old_val.type, 1.0)
        )
        new_val = (
            self.builder.sub(old_val, one)
            if old_val.type == LLVM_INT
            else self.builder.fsub(old_val, one)
        )
        self.builder.store(new_val, ptr)
        return None

    def visitFuncCall(self, ctx: LiteScriptParser.FuncCallContext):
        # funcCall pode ser: ID '(' argList? ')' | printStat | inputStat | castStat
        if ctx.printStat():
            return self.visit(ctx.printStat())
        elif ctx.inputStat():
            return self.visit(ctx.inputStat())
        elif ctx.castStat():
            return self.visit(ctx.castStat())
        elif ctx.ID():
            func_name = ctx.ID().getText()
            fn = self.module.globals.get(func_name)
            if not fn:
                return ir.Constant(LLVM_INT, 0)

            args = []
            if ctx.argList():
                for expr_ctx in ctx.argList().expr():
                    # Verificar se é um acesso a variável (potencialmente array)
                    if (
                        hasattr(expr_ctx, "varConstAccess")
                        and expr_ctx.varConstAccess()
                    ):
                        access = expr_ctx.varConstAccess()
                        # Se é ID simples (não vecAccess), pode ser array
                        if access.ID() and not access.vecAccess():
                            name = access.ID().getText()
                            ptr = self._get_var(name)
                            if ptr and isinstance(ptr.type.pointee, ir.ArrayType):
                                # É um array - passar o ponteiro diretamente
                                args.append(ptr)
                                continue
                    # Caso padrão: avaliar expressão normalmente
                    args.append(self.visit(expr_ctx))

            result = self.builder.call(fn, args)
            return result
        return None

    def visitCastStat(self, ctx: LiteScriptParser.CastStatContext):
        target_type = ctx.PRIMTYPE().getText()
        val = self.visit(ctx.expr())

        if target_type == "int":
            if val.type == LLVM_REAL:
                return self.builder.fptosi(val, LLVM_INT)
            elif val.type == LLVM_BOOL:
                return self.builder.zext(val, LLVM_INT)
            return val
        elif target_type == "real":
            if val.type == LLVM_INT:
                return self.builder.sitofp(val, LLVM_REAL)
            elif val.type == LLVM_BOOL:
                bval = self.builder.zext(val, LLVM_INT)
                return self.builder.sitofp(bval, LLVM_REAL)
            return val
        elif target_type == "bool":
            if val.type == LLVM_INT:
                return self.builder.icmp_signed("!=", val, ir.Constant(LLVM_INT, 0))
            elif val.type == LLVM_REAL:
                return self.builder.fcmp_ordered("!=", val, ir.Constant(LLVM_REAL, 0.0))
            return val
        elif target_type == "str":
            # Converter valores básicos para string
            sprintf = self.module.globals.get("sprintf")
            # Alocar buffer local (tamanho fixo suficiente)
            buf_arr_ty = ir.ArrayType(ir.IntType(8), 128)
            buf = self.builder.alloca(buf_arr_ty, name="cast_str_buf")
            buf_ptr = self.builder.bitcast(buf, LLVM_STR)

            # Selecionar formato e argumentos
            if val.type == LLVM_INT:
                fmt = self._const_string("%d")
                self.builder.call(sprintf, [buf_ptr, fmt, val])
                return buf_ptr
            elif isinstance(val.type, ir.DoubleType):
                fmt = self._const_string("%f")
                self.builder.call(sprintf, [buf_ptr, fmt, val])
                return buf_ptr
            elif val.type == LLVM_BOOL:
                # Escrever "true" ou "false"
                true_bb = self.function.append_basic_block("cast_str_true")
                false_bb = self.function.append_basic_block("cast_str_false")
                end_bb = self.function.append_basic_block("cast_str_end")
                self.builder.cbranch(val, true_bb, false_bb)

                # true branch
                self.builder.position_at_end(true_bb)
                self.builder.call(
                    sprintf,
                    [buf_ptr, self._const_string("%s"), self._const_string("true")],
                )
                self.builder.branch(end_bb)

                # false branch
                self.builder.position_at_end(false_bb)
                self.builder.call(
                    sprintf,
                    [buf_ptr, self._const_string("%s"), self._const_string("false")],
                )
                self.builder.branch(end_bb)

                self.builder.position_at_end(end_bb)
                return buf_ptr
            elif isinstance(val.type, ir.PointerType):
                # Já é string: copiar para buffer via sprintf "%s"
                fmt = self._const_string("%s")
                self.builder.call(sprintf, [buf_ptr, fmt, val])
                return buf_ptr
            # Outros tipos: retornar string vazia
            return self._const_string("")
        return val

    def visitReturnStat(self, ctx: LiteScriptParser.ReturnStatContext):
        val = self.visit(ctx.expr()) if ctx.expr() else None
        if val is None:
            self.builder.ret_void()
        else:
            self.builder.ret(val)
        return None

    def visitIfStat(self, ctx: LiteScriptParser.IfStatContext):
        # ifStat: IF '(' expr ')' '{' statBlock '}' NL* (ELSE IF '(' expr ')' '{' statBlock '}' NL*)* (ELSE '{' statBlock '}')?

        exprs = ctx.expr()  # Lista de condições
        blocks = ctx.statBlock()  # Lista de blocos

        num_conditions = len(exprs)
        has_final_else = len(blocks) > num_conditions

        merge_bb = self.function.append_basic_block("if.merge")

        # Processar sequencialmente: if, else-ifs, else
        for i in range(num_conditions):
            # Avaliar condição
            cond = self.visit(exprs[i])

            # Criar blocos
            then_bb = self.function.append_basic_block(f"if.then.{i}")

            # Determinar o bloco de falha (próximo else-if, else final, ou merge)
            if i < num_conditions - 1:
                fail_bb = self.function.append_basic_block(f"if.elif.{i+1}")
            elif has_final_else:
                fail_bb = self.function.append_basic_block("if.else")
            else:
                fail_bb = merge_bb

            # Branch condicional
            self.builder.cbranch(cond, then_bb, fail_bb)

            # Processar bloco then
            self.builder.position_at_end(then_bb)
            self.visit(blocks[i])
            if not self.builder.block.is_terminated:
                self.builder.branch(merge_bb)

            # Posicionar no bloco de falha para a próxima iteração
            if i < num_conditions - 1:
                self.builder.position_at_end(fail_bb)

        # Processar bloco ELSE final
        if has_final_else:
            # Posicionar no bloco else que foi criado como fail_bb da última condição
            self.builder.position_at_end(fail_bb)
            self.visit(blocks[-1])
            if not self.builder.block.is_terminated:
                self.builder.branch(merge_bb)

        self.builder.position_at_end(merge_bb)
        return None

    def visitWhileStat(self, ctx: LiteScriptParser.WhileStatContext):
        cond_bb = self.function.append_basic_block("while.cond")
        body_bb = self.function.append_basic_block("while.body")
        end_bb = self.function.append_basic_block("while.end")

        self.builder.branch(cond_bb)
        self.builder.position_at_end(cond_bb)
        cond = self.visit(ctx.expr())
        self.builder.cbranch(cond, body_bb, end_bb)

        self.builder.position_at_end(body_bb)
        self.loop_stack.append((cond_bb, end_bb))
        self.visit(ctx.statBlock())
        self.loop_stack.pop()
        if not self.builder.block.is_terminated:
            self.builder.branch(cond_bb)

        self.builder.position_at_end(end_bb)
        return None

    def visitForStat(self, ctx: LiteScriptParser.ForStatContext):
        # Init
        if ctx.forLeftStat():
            self.visit(ctx.forLeftStat())

        cond_bb = self.function.append_basic_block("for.cond")
        body_bb = self.function.append_basic_block("for.body")
        incr_bb = self.function.append_basic_block("for.incr")
        end_bb = self.function.append_basic_block("for.end")

        self.builder.branch(cond_bb)

        # Condition
        self.builder.position_at_end(cond_bb)
        if ctx.expr():
            cond = self.visit(ctx.expr())
            self.builder.cbranch(cond, body_bb, end_bb)
        else:
            self.builder.branch(body_bb)

        # Body
        self.builder.position_at_end(body_bb)
        self.loop_stack.append((incr_bb, end_bb))
        self.visit(ctx.statBlock())
        self.loop_stack.pop()
        if not self.builder.block.is_terminated:
            self.builder.branch(incr_bb)

        # Increment
        self.builder.position_at_end(incr_bb)
        if ctx.forRightStat():
            self.visit(ctx.forRightStat())
        self.builder.branch(cond_bb)

        self.builder.position_at_end(end_bb)
        return None

    def visitBreakStat(self, ctx: LiteScriptParser.BreakStatContext):
        if self.loop_stack:
            _, break_bb = self.loop_stack[-1]
            self.builder.branch(break_bb)
        return None

    def visitPrintStat(self, ctx: LiteScriptParser.PrintStatContext):
        values: List[ir.Value] = []
        if hasattr(ctx, "expr") and ctx.expr():
            for expr_ctx in ctx.expr():
                values.append(self.visit(expr_ctx))
        printf = self.module.globals.get("printf")
        first = True
        for v in values:
            if v is None:
                continue
            # Inserir espaço antes dos parâmetros (exceto o primeiro)
            if not first:
                self.builder.call(printf, [self._const_string(" ")])
            first = False
            if v.type == LLVM_BOOL:
                # Para bool, imprimir 'true' ou 'false'
                true_bb = self.function.append_basic_block("print_true")
                false_bb = self.function.append_basic_block("print_false")
                end_bb = self.function.append_basic_block("print_end")
                self.builder.cbranch(v, true_bb, false_bb)

                self.builder.position_at_end(true_bb)
                self.builder.call(printf, [self._const_string("true")])
                self.builder.branch(end_bb)

                self.builder.position_at_end(false_bb)
                self.builder.call(printf, [self._const_string("false")])
                self.builder.branch(end_bb)

                self.builder.position_at_end(end_bb)
            else:
                fmt = (
                    "%d"
                    if v.type == LLVM_INT
                    else ("%f" if isinstance(v.type, ir.DoubleType) else "%s")
                )
                cfmt = self._const_string(fmt)
                self.builder.call(printf, [cfmt, v])
        self.builder.call(printf, [self._const_string("\n")])
        return None

    def visitInputStat(self, ctx: LiteScriptParser.InputStatContext):
        # input(var1, var2, ...) - lê valores e armazena nas variáveis
        scanf = self.module.globals.get("scanf")

        for id_node in ctx.ID():
            var_name = id_node.getText()
            var_ptr = self._get_var(var_name)

            if var_ptr is None:
                raise CodeGenError(f"Variável '{var_name}' não encontrada em input")

            var_type = var_ptr.type.pointee

            # Determinar formato de scanf baseado no tipo da variável
            if var_type == LLVM_INT:
                fmt = self._const_string("%d")
                self.builder.call(scanf, [fmt, var_ptr])
            elif isinstance(var_type, ir.DoubleType):
                fmt = self._const_string("%lf")
                self.builder.call(scanf, [fmt, var_ptr])
            elif isinstance(var_type, ir.PointerType):
                # String - precisa alocar buffer temporário
                arr_ty = ir.ArrayType(ir.IntType(8), 256)
                temp = self.builder.alloca(arr_ty)
                ptr = self.builder.bitcast(temp, LLVM_STR)
                fmt = self._const_string("%255s")
                self.builder.call(scanf, [fmt, ptr])
                # Armazenar ponteiro na variável
                self.builder.store(ptr, var_ptr)
            elif var_type == LLVM_BOOL:
                # Bool - ler como int e converter
                temp = self.builder.alloca(LLVM_INT)
                fmt = self._const_string("%d")
                self.builder.call(scanf, [fmt, temp])
                val = self.builder.load(temp)
                # Converter para bool (0 = false, != 0 = true)
                bool_val = self.builder.icmp_signed("!=", val, ir.Constant(LLVM_INT, 0))
                self.builder.store(bool_val, var_ptr)
            else:
                raise CodeGenError(f"Tipo não suportado para input: {var_type}")

        return None

    def _const_string(self, s: str) -> ir.Value:
        name = f".fmt.{abs(hash(s))}"
        existing = self.module.globals.get(name)
        if existing is not None:
            return self.builder.bitcast(existing, LLVM_STR)
        data = bytearray(s.encode("utf-8") + b"\x00")
        arr_ty = ir.ArrayType(ir.IntType(8), len(data))
        gv = ir.GlobalVariable(self.module, arr_ty, name=name)
        gv.linkage = "internal"
        gv.global_constant = True
        gv.initializer = ir.Constant(arr_ty, data)
        gv.align = 1
        return self.builder.bitcast(gv, LLVM_STR)

    def _setup_utf8_console(self):
        """Configura o console para UTF-8"""
        setlocale = self.module.globals.get("setlocale")
        
        # setlocale(LC_ALL, ".UTF-8") ou setlocale(LC_ALL, "")
        # LC_ALL = 0
        lc_all = ir.Constant(LLVM_INT, 0)
        locale_str = self._const_string(".UTF-8")
        self.builder.call(setlocale, [lc_all, locale_str])

    def _to_real(self, v: ir.Value) -> ir.Value:
        if isinstance(v.type, ir.DoubleType):
            return v
        if v.type == LLVM_INT or v.type == LLVM_BOOL:
            return self.builder.sitofp(v, LLVM_REAL)
        return v

    def _init_array_from_vecinst(
        self,
        array_ptr: ir.Value,
        vecinst_ctx,
        var_type: Type_,
        indices: List[ir.Value] = None,
    ):
        """Inicializa array recursivamente a partir de vecInst"""
        if indices is None:
            indices = [ir.Constant(LLVM_INT, 0)]  # índice base para GEP

        # Coletar elementos: expr() e vecInst() retornam listas
        expr_list = vecinst_ctx.expr() if vecinst_ctx.expr() else []
        vecinst_list = vecinst_ctx.vecInst() if vecinst_ctx.vecInst() else []

        # Combinar em uma única lista mantendo a ordem
        # Se só há expressões, usar expr_list
        # Se só há vecInsts, usar vecinst_list
        # Se há ambos, precisamos intercalar baseado na ordem no texto

        if vecinst_list:
            # Arrays multidimensionais - cada vecInst é uma sublista
            for idx, vecinst_child in enumerate(vecinst_list):
                current_indices = indices + [ir.Constant(LLVM_INT, idx)]
                self._init_array_from_vecinst(
                    array_ptr, vecinst_child, var_type, current_indices
                )
        elif expr_list:
            # Array 1D - cada expr é um valor
            for idx, expr_child in enumerate(expr_list):
                current_indices = indices + [ir.Constant(LLVM_INT, idx)]
                val = self.visit(expr_child)
                elem_ptr = self.builder.gep(array_ptr, current_indices)
                self.builder.store(val, elem_ptr)

    def _extract_type(self, type_ctx: LiteScriptParser.TypeContext) -> Type_:
        base = None
        dims: List[int] = []
        if type_ctx.PRIMTYPE():
            base = type_ctx.PRIMTYPE().getText()
        elif type_ctx.ID():
            base = type_ctx.ID().getText()
        if type_ctx.vecShape():
            for i in range(len(type_ctx.vecShape().INT())):
                dims.append(int(type_ctx.vecShape().INT(i).getText()))
        return Type_(base, is_array=len(dims) > 0, array_dims=dims)


def generate_ir(
    module_input_ctx: LiteScriptParser.ProgContext,
    functions: Dict[str, FunctionPrototype],
    classes: Dict[str, ClassDefinition],
    debug: bool = False,
) -> ir.Module:
    gen = CodeGenerator(functions, classes, debug_mode=debug)
    return gen.visitProg(module_input_ctx)
