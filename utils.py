RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE = "\033[97m"
RESET = "\033[0m"


class Type_:
    """Representa informações de tipo"""

    def __init__(self, base_type: str, is_array: bool = False, array_dims: list = None):
        self.base_type = base_type
        self.is_array = is_array
        self.array_dims = array_dims or []

    def __eq__(self, other):
        """Verifica se dois tipos são exatamente iguais"""
        if not isinstance(other, Type_):
            return False
        return (
            self.base_type == other.base_type
            and self.is_array == other.is_array
            and self.array_dims == other.array_dims
        )

    def __repr__(self):
        array_str = (
            "".join([f"[{dim}]" for dim in self.array_dims]) if self.is_array else ""
        )
        return f"{self.base_type}{array_str}"


class Parameter:
    """Representa um parâmetro de função ou método"""

    def __init__(
        self,
        param_type: str,
        name: str,
        is_array: bool = False,
        array_dims: list = None,
    ):
        self.type = Type_(param_type, is_array, array_dims)
        self.name = name

    def __repr__(self):
        return f"{self.type} {self.name}"


class FunctionPrototype:
    """Representa o protótipo de uma função"""

    def __init__(
        self,
        name: str,
        return_type: str,
        params: list[Parameter],
    ):
        self.name = name
        self.return_type = Type_(return_type)
        self.params = params

    def __repr__(self):
        params_str = ", ".join([str(p) for p in self.params])
        return f"{self.return_type} {self.name}({params_str})"


class ClassAttribute:
    """Representa um atributo de classe"""

    def __init__(
        self,
        attr_type: str,
        name: str,
        is_array: bool = False,
        array_dims: list[int] = None,
    ):
        self.type = Type_(attr_type, is_array, array_dims)
        self.name = name

    def __repr__(self):
        return f"{self.type} {self.name}"


class ClassDefinition:
    """Representa uma definição de classe"""

    def __init__(self, name: str):
        self.name = name
        self.attributes: dict[str, ClassAttribute] = {}
        self.constructor: FunctionPrototype = None
        self.methods: dict[str, FunctionPrototype] = {}

    def add_attribute(self, attr: ClassAttribute):
        self.attributes[attr.name] = attr

    def set_constructor(self, constructor: FunctionPrototype):
        self.constructor = constructor

    def add_method(self, method: FunctionPrototype):
        self.methods[method.name] = method

    def __repr__(self):
        attrs_str = "\n  ".join([str(attr) for attr in self.attributes.values()])
        methods_str = "\n  ".join([str(method) for method in self.methods.values()])
        const_str = f"\n  {self.constructor}" if self.constructor else ""
        return f"class {self.name} {{\n  {attrs_str}{const_str}\n  {methods_str}\n}}"
