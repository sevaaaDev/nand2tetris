from parser import Parser
from lexer import Lexer
from codewriter import CodeWriter

def test_expr():
    print("test_expr")
    terms = ["1", "foo", "bar()", "bar.baz()", "foo.bar()", "null", "this", "false", "true", "(5 + 10)", "-1", "~true", "5 > (10 - 5)"]
    with open("test_expr.vm", "w") as f:
        for t in terms:
            f.write(f"// TEST: {t}\n")
            c = CodeWriter(f)
            c.sym_table.defineLocal("foo", "local", "int")
            l = Lexer(t)
            p = Parser(l, c)
            p.jack_expr()

def test_let():
    print("test_let")
    with open("test_let.vm", "w") as f:
        f.write("\n")

test_expr()
test_let()
