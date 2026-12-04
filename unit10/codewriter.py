import tokens
import sys

# var is (segment, n, type)

class Counter():
    def __init__(self, start = 0):
        self._i = start

    def reset(self, to = 0):
        self._i = to

    def i(self):
        i = self._i
        self._i += 1
        return i

class SymbolTable:
    def __init__(self):
        self._table = [{}, {}]
        self._local_counter = Counter()
        self._arg_counter = Counter()
        self._static_counter = Counter()
        self._field_counter = Counter()

    def reset_local(self):
        self._table[1] = {}
        self._local_counter.reset()
        self._arg_counter.reset()

    def define(self, name, segment, type):
        if segment == "static" or segment == "this":
            self.defineClass(name, segment, type)
        if segment == "local" or segment == "argument":
            if name in self._table[0]:
                print(f"warn: shadowing variable '{name}' that has been declared in class", file=sys.stderr)
            self.defineLocal(name, segment, type)

    def defineClass(self, name, segment, type):
        if name in self._table[0]:
            raise LookupError(f"{name} already defined in scope class")
        if segment == "this":
            self._table[0][name] = (segment, self._field_counter.i(), type)
        if segment == "static":
            self._table[0][name] = (segment, self._static_counter.i(), type)

    def defineLocal(self, name, segment, type):
        if name in self._table[1]:
            raise LookupError(f"{name} already defined in scope local")
        if segment == "argument":
            self._table[1][name] = (segment, self._arg_counter.i(), type)
        if segment == "local":
            self._table[1][name] = (segment, self._local_counter.i(), type)

    def _lookup_class(self, name):
        if name in self._table[0]:
            return self._table[0][name]
        return None

    def _lookup_local(self, name):
        if name in self._table[1]:
            return self._table[1][name]
        return None

    def lookup(self, name):
        var = self._lookup_local(name)
        if var is None:
            var = self._lookup_class(name)
        if var is None:
            raise LookupError(f"no var named '{name}'")
        return var

    def local_count(self):
        return sum(1 for _, var in self._table[1].items() if var[0] == "local")
    def arg_count(self):
        return sum(1 for _, var in self._table[1].items() if var[0] == "argument")
    def field_count(self):
        return sum(1 for _, var in self._table[0].items() if var[0] == "this")
    def class_count(self):
        return sum(1 for _, var in self._table[0].items() if var[0] == "static")


JACK_OP_to_VM_OP = {
    tokens.PLUS: "add",
    tokens.STAR: "mult",
    tokens.MINUS: "sub",
    tokens.SLASH: "div",
    tokens.AMPERSAND: "and",
    tokens.PIPE: "or",
    tokens.GREATER: "gt",
    tokens.LESS: "lt",
    tokens.EQUAL: "eq",
    tokens.NEGATE: "not",
}

class CodeWriter:
    def __init__(self, outfile):
        self._c = False
        self._o = outfile 
        self._class = ""
        self._fun_name = ""
        self._fun_kind = ""
        self._fun_return = ""
        self.sym_table = SymbolTable()
        self.narg = Counter()
        self.label_counter = Counter()

    def set_class(self, name):
        self._class = name

    def set_fun(self, name, kind, return_type):
        self._fun_name = name
        self._fun_kind = kind
        self._fun_return= return_type
        self.label_counter.reset()
        self.sym_table.reset_local()

    def gen_label(self, prefix):
        return f"{prefix}__{self._class}.{self._fun_name}.{self.label_counter.i()}"

    def c(self, *code):
        if self._c:
            self.w(*code)

    def w(self, *code):
        for c in code:
            self._o.write(c)
            self._o.write('\n')

    def write_push(self, segment, n):
        self.w(f"push {segment} {n}")
        
    def write_pop(self, segment, n):
        self.w(f"pop {segment} {n}")

    def write_op(self, op):
        if op == tokens.STAR:
            self.w("call Math.multiply 2")
            return
        if op == tokens.SLASH:
            self.w("call Math.divide 2")
            return
        if op == "--":
            self.w("neg")
            return
        self.w(f"{JACK_OP_to_VM_OP[op]}")

    def write_call(self, name):
        self.w(f"call {name} {self.narg.i()}")
        self.narg.reset()

    def write_call_this(self, name):
        self.w(f"call {self._class}.{name} {self.narg.i()}")
        self.narg.reset()

    def write_return(self):
        self.w("return")

    def write_label(self, label):
        self.w(f"label {label}")

    def write_ifgoto(self, label):
        self.w(f"if-goto {label}")

    def write_goto(self, label):
        self.w(f"goto {label}")

    def write_fun(self):
        self.w(f"function {self._class}.{self._fun_name} {self.sym_table.local_count()}")
        if self._fun_kind == "method":
            self.w("push argument 0", "pop pointer 0")
        elif self._fun_kind == "constructor":
            self.w(f"push constant {self.sym_table.field_count()}", f"call Memory.alloc 1", "pop pointer 0")

    def handle_string(self, string):
        self.w(f"push constant {len(string)}", "call String.new 1")
        for c in string:
            self.w(f"push constant {ord(c)}", "call String.appendChar 2")
