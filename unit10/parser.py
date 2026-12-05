from lexer import Lexer
import tokens

class OutputWriter:
    def __init__(self):
        self._indent = 0

    def print(self, text):
        # print("\t" * self._indent + str(text))
        pass
    def indent(self):
        self._indent += 1

    def deindent(self):
        self._indent -= 1

class Parser:
    TYPE = (tokens.INT, tokens.CHAR, tokens.BOOLEAN, tokens.IDENTIFIER)
    OP = (tokens.PLUS, tokens.MINUS, tokens.STAR, tokens.SLASH, tokens.AMPERSAND, tokens.PIPE, tokens.LESS, tokens.GREATER, tokens.EQUAL)
    def __init__(self, lexer: Lexer, owriter):
        self.lexer = lexer
        self.lastToken = None
        self._2lastToken = None 
        self.owriter = owriter

    def peek(self):
        if self.lastToken is None:
            self.lastToken = self.lexer.lex()
        return self.lastToken

    def eat(self):
        newTok = self.lastToken
        self._2lastToken = self.lastToken
        self.lastToken = None
        return newTok 

    def check(self, *tok: str):
        for t in tok:
            if self.peek()[0] == t:
                return True
        return False

    def expect(self, *tok: str) -> str:
        if not self.check(*tok):
            self.lastToken = self._2lastToken
            raise SyntaxError(f"expecting: '{tok[0] if len(tok) == 1 else tok}'")
        return self.eat()

    def expectRule(self, rule, msg, *arg):
        res = rule(*arg)
        if res is None:
            self.lastToken = self._2lastToken
            raise SyntaxError(msg)
        return res

    def main(self):
        return self.expectRule(self.jack_class, "expecting a class definition")

    def jack_class(self):
        if not self.check(tokens.CLASS):
            return
        self.eat()
        class_name = self.expect(tokens.IDENTIFIER)
        self.expect(tokens.LEFT_BRACE)
        self.owriter.set_class(class_name[1])
        self.jack_classVarDec()
        # INFO: the grammar below ignore misdefined function, and
        # just assume that no further declaration happen, thus the parser
        # naively gives missing closing brace error
        self.jack_subroutineDec()
        self.expect(tokens.RIGHT_BRACE)
        return True

    def jack_classVarDec(self):
        if not self.check(tokens.STATIC, tokens.FIELD):
            return
        while self.check(tokens.STATIC, tokens.FIELD):
            kind = self.eat()
            self._var_dec("this" if kind[1] == "field" else "static")
            self.expect(tokens.SEMICOLON)
        return True

    def jack_subroutineDec(self):
        if not self.check(tokens.CONSTRUCTOR, tokens.METHOD, tokens.FUNCTION):
            return
        while self.check(tokens.CONSTRUCTOR, tokens.METHOD, tokens.FUNCTION):
            kind = self.eat()
            fun_type = self.expect(*Parser.TYPE, tokens.VOID)
            fun_name = self.expect(tokens.IDENTIFIER)
            self.owriter.set_fun(fun_name[1], kind[1], fun_type[1])
            # this is to offset the arg n in method
            if kind[1] == "method":
                self.owriter.sym_table.define("", "argument", "void")
            self.expect(tokens.LEFT_PAREN)
            self.jack_paramList()
            self.expect(tokens.RIGHT_PAREN)
            self.expectRule(self.jack_subroutineBody, "expecting subroutine body")
        # if not self.check(tokens.RIGHT_BRACE):
        #     self.eat()
        #     self.expect(tokens.CONSTRUCTOR, tokens.METHOD, tokens.FUNCTION)
        return True

    def jack_subroutineBody(self):
        if not self.check(tokens.LEFT_BRACE):
            return
        self.eat()
        while self.check(tokens.VAR):
            self.eat()
            self._var_dec("local")
            self.expect(tokens.SEMICOLON)
        self.owriter.write_fun()
        self.jack_statements()
        self.expect(tokens.RIGHT_BRACE)
        return True

    def _var_dec(self, kind):
        var_type = self.expect(*Parser.TYPE)
        var_name = self.expect(tokens.IDENTIFIER)
        self.owriter.sym_table.define(var_name[1], kind, var_type[1])
        while self.check(tokens.COMMA):
            self.eat()
            var_name = self.expect(tokens.IDENTIFIER)
            self.owriter.sym_table.define(var_name[1], kind, var_type[1])

    def jack_paramList(self):
        if not self.check(*Parser.TYPE):
            return
        var_type = self.eat()
        var_name = self.expect(tokens.IDENTIFIER)
        self.owriter.sym_table.define(var_name[1], "argument", var_type[1])
        while self.check(tokens.COMMA):
            self.eat()
            var_type = self.expect(*Parser.TYPE)
            var_name = self.expect(tokens.IDENTIFIER)
            self.owriter.sym_table.define(var_name[1], "argument", var_type[1])
        return True

    def jack_statements(self):
        if (self.jack_let() or self.jack_if() or self.jack_while() or self.jack_do() or self.jack_return()) is None:
            return
        while self.jack_let() or self.jack_if() or self.jack_while() or self.jack_do() or self.jack_return():
            pass
        return True

    def jack_let(self):
        is_array = False
        if not self.check(tokens.LET):
            return
        self.eat()
        var_name = self.expect(tokens.IDENTIFIER)
        try:
            var = self.owriter.sym_table.lookup(var_name[1])
        except:
            raise LookupError(f"no var named {var_name[1]}")
        if self.check(tokens.LEFT_BRACKET):
            self.eat();
            is_array = True
            self.owriter.write_push(var[0], var[1])
            self.expectRule(self.jack_expr, "expecting expression")
            self.owriter.write_op("+")
            self.owriter.write_pop("temp", "1")
            self.expect(tokens.RIGHT_BRACKET)
        self.expect(tokens.EQUAL)
        self.expectRule(self.jack_expr, "expecting expression")
        if is_array:
            self.owriter.write_push("temp", "1")
            self.owriter.write_pop("pointer", "1")
            self.owriter.write_pop("that", "0")
        else:
            self.owriter.write_pop(var[0], var[1])
        self.expect(tokens.SEMICOLON)
        return True

    def jack_if(self):
        if not self.check(tokens.IF):
            return
        self.eat()
        self.owriter.w("// === IF === ")
        self.expect(tokens.LEFT_PAREN)
        self.expectRule(self.jack_expr, "expecting expression")
        self.expect(tokens.RIGHT_PAREN)

        label1 = self.owriter.gen_label("ELSE")
        label2 = self.owriter.gen_label("IF")

        self.owriter.write_op("~")
        self.owriter.write_ifgoto(label1)

        self.expect(tokens.LEFT_BRACE)
        self.expectRule(self.jack_statements, "expecting statements")
        self.expect(tokens.RIGHT_BRACE)
        self.owriter.write_goto(label2)
        self.owriter.write_label(label1)
        if self.check(tokens.ELSE):
            self.eat()
            self.expect(tokens.LEFT_BRACE)
            self.expectRule(self.jack_statements, "expecting statements")
            self.expect(tokens.RIGHT_BRACE)
        self.owriter.write_label(label2)
        self.owriter.w("// === ENDIF === ")
        return True

    def jack_while(self):
        if not self.check(tokens.WHILE):
            return
        self.eat()
        self.owriter.w("// === WHILE === ")

        l1 = self.owriter.gen_label("WHILE")
        l2 = self.owriter.gen_label("WHILE")
        self.owriter.write_label(l1)
        
        self.expect(tokens.LEFT_PAREN)
        self.expectRule(self.jack_expr, "expecting expression")
        self.expect(tokens.RIGHT_PAREN)

        self.owriter.write_op("~")
        self.owriter.write_ifgoto(l2)

        self.expect(tokens.LEFT_BRACE)
        self.expectRule(self.jack_statements, "expecting statements")
        self.expect(tokens.RIGHT_BRACE)

        self.owriter.write_goto(l1)

        self.owriter.write_label(l2)
        self.owriter.w("// === ENDWHILE === ")
        return True

    def jack_do(self):
        if not self.check(tokens.DO):
            return
        self.eat()
        var_name = self.expect(tokens.IDENTIFIER)
        self.expectRule(self.jack_subroutineCall, "expecting subroutine call", var_name)
        self.expect(tokens.SEMICOLON)
        self.owriter.write_pop("temp", "0")
        return True

    def jack_return(self):
        if not self.check(tokens.RETURN):
            return
        self.eat()
        if self.jack_expr() is None:
            self.owriter.write_push("constant", "0")
        self.expect(tokens.SEMICOLON)
        self.owriter.write_return()
        return True

    def jack_subroutineCall(self, ident):
        dot = False
        method = True
        var = ("pointer", "0", "")
        if self.check(tokens.DOT):
            dot = True
            self.eat()
            ident2 = self.expect(tokens.IDENTIFIER)
            try:
                var = self.owriter.sym_table.lookup(ident[1])
                class_name = var[2]
            except:
                class_name = ident[1]
                method = False
        if dot:
            self.expect(tokens.LEFT_PAREN)
        elif self.check(tokens.LEFT_PAREN):
            self.eat()
        else:
            return
        self.owriter.w("// == subroutine call ==")
        if method:
            self.owriter.narg.i()
            self.owriter.write_push(var[0], var[1])
        self.jack_exprList()
        self.expect(tokens.RIGHT_PAREN)
        if dot:
            self.owriter.write_call(f"{class_name}.{ident2[1]}")
        else:
            self.owriter.write_call_this(f"{ident[1]}")
        return True

    def jack_exprList(self):
        if self.jack_expr() is None:
            return
        self.owriter.narg.i()
        while self.check(tokens.COMMA):
            self.eat()
            self.expectRule(self.jack_expr, "expecting expression")
            self.owriter.narg.i()
        return True

    def jack_expr(self):
        if self.jack_term() is None:
            return
        while self.check(*Parser.OP):
            op = self.eat()
            self.expectRule(self.jack_term, "expecting expression")
            self.owriter.write_op(op[0])
        return True

    def jack_term(self):
        if self.check(tokens.INTEGER):
            self.owriter.w("// = integer =")
            integer = self.eat()
            self.owriter.write_push("constant", integer[1])
            return True
        if self.check(tokens.STRING):
            # TODO: STRING
            # push len
            # call String.new
            # push char
            # call String.append
            string = self.eat()
            self.owriter.handle_string(string[1])
            return True
        if self.check(tokens.TRUE):
            self.owriter.w("// = true =")
            self.owriter.write_push("constant", "1")
            self.owriter.write_op("--")
            self.eat()
            return True
        if self.check(tokens.FALSE):
            self.owriter.w("// = false =")
            self.owriter.write_push("constant", "0")
            self.eat()
            return True
        if self.check(tokens.NULL):
            self.owriter.w("// = null =")
            self.owriter.write_push("constant", "0")
            self.eat()
            return True
        if self.check(tokens.THIS):
            self.owriter.w("// = this =")
            self.owriter.write_push("pointer", "0")
            self.eat()
            return True
        if self.check(tokens.IDENTIFIER):
            var_name = self.peek()
            self.eat()
            if self.jack_subroutineCall(var_name):
                return True
            var = self.owriter.sym_table.lookup(var_name[1])
            self.owriter.w("// = var =")
            self.owriter.write_push(var[0], var[1])
            if self.check(tokens.LEFT_BRACKET):
                self.eat()
                self.expectRule(self.jack_expr, "expecting expression")
                self.expect(tokens.RIGHT_BRACKET)
                self.owriter.write_op("+")
                self.owriter.write_pop("pointer", "1")
                self.owriter.write_push("that", "0")
            return True
        if self.check(tokens.LEFT_PAREN):
            self.eat()
            self.expectRule(self.jack_expr, "expecting expression")
            self.expect(tokens.RIGHT_PAREN)
            return True
        if self.check(tokens.MINUS) or self.check(tokens.NEGATE):
            kind = self.eat()
            self.expectRule(self.jack_term, "expecting expression")
            if kind[0] == tokens.NEGATE:
                self.owriter.w("// = not =")
                self.owriter.write_op("~") 
            if kind[0] == tokens.MINUS:
                self.owriter.w("// = neg =")
                self.owriter.write_op("--") 
            return True
        return 

