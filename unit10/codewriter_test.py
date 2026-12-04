from parser import Parser
from lexer import Lexer
from codewriter import CodeWriter

def test_expr():
    print("test_expr")
    terms = ["1", "foo", "bar(3, 3+1)", "bar()", "bar.baz()", "foo.bar()", "null", "this", "false", "true", "(5 + 10)", "-1", "~true", "5 > (10 - 5)", "foo[5]", "foo[3 + 1]", '"hello"']
    with open("test_expr.vm", "w") as f:
        for t in terms:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            c.sym_table.defineLocal("foo", "local", "int")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_expr()

def test_let():
    print("test_let")
    test = ["let foo = 1;", "let bar[0] = 1;", "let bar[1] = bar[0];", 'let foo = "hell";']
    with open("test_let.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            c.sym_table.defineLocal("foo", "local", "int")
            c.sym_table.defineLocal("bar", "local", "Array")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_let()

def test_return():
    print("test_return")
    test = ["return;", "return 3;"]
    with open("test_return.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_return()

def test_do():
    print("test_do")
    test = ["do foo();", "do foo.bar();"]
    with open("test_do.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            c.sym_table.defineLocal("foo", "local", "int")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_do()

def test_if():
    print("test_if")
    test = ["if (true) { return 1+2; }", "if (true) {return 1;} else {return 2;}"]
    with open("test_if.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            c.set_fun("foo", "method", "void")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_if()

def test_while():
    print("test_while")
    test = ["while (true) { return 1; }"]
    with open("test_while.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            c.set_fun("foo", "method", "void")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_while()

def test_fun():
    print("test_fun")
    test = ["function int foo(int i) {return i + 1;}", "method void foo(boolean a) {return a;}", "constructor Main new(int a, int b) {var int c; let c = a; return this;}"]
    with open("test_fun.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.set_class("Main")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_subroutineDec()

def test_class():
    print("test_class")
    test = ["""
class Main {
    field int a, b;
    static boolean state, accept;
    field Array name;

    constructor Main new() {
        let a = 1;
        let b = 2;
        let name = Array.new(10);
        return this;
    }

    method int sum() {
        return a + b;
    }

    function void init() {
        let state = true;
        let accept = false;
    }
}"""]
    with open("test_class.vm", "w") as f:
        for t in test:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_class()


for name, func in list(globals().items()):
    if name.startswith("test_") and callable(func):
        func()
