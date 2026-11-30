from parser import Parser
from lexer import Lexer
from codewriter import CodeWriter

def test_expr():
    print("test_expr")
    terms = ["1", "foo", "bar(3, 3+1)", "bar()", "bar.baz()", "foo.bar()", "null", "this", "false", "true", "(5 + 10)", "-1", "~true", "5 > (10 - 5)", "foo[5]", "foo[3 + 1]"]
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
    with open("test_let.vm", "w") as f:
        f.write("\n")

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
    with open("test_if.vm", "w") as f:
        f.write("\n")

def test_while():
    print("test_while")
    with open("test_while.vm", "w") as f:
        f.write("\n")

for name, func in list(globals().items()):
    if name.startswith("test_") and callable(func):
        func()
