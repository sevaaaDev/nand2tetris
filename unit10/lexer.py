import tokens

# TODO: Error Handling Overhaul
# Token is a tuple of
# - type
# - value
# - linenum
# - column
# because parser already treat it as tuple, we gonna extend the tuple rather than
# change it into record
# (type, value, linenum, column)

def is_char(c: str) -> bool:
    return c.isalnum() or c == "_"

def is_string(c: str) -> bool:
    return c != '"' and c != "\n" and c != ""

class Lexer():
    def __init__(self, filestr: str):
        self.filestr = filestr
        self.cursor = 0
        self.linenum = 1
        self.last_newline_index = 0
        return

    def current_col(self):
        return self.cursor - self.last_newline_index

    def hasMoreChar(self):
        return len(self.filestr) > self.cursor

    def nextChar(self):
        cur = self.cursor
        self.cursor += 1
        return self.filestr[cur]

    def peek(self) -> str:
        return self.filestr[self.cursor] if self.hasMoreChar() else ""

    def spit_token(self, type, value):
        return (type, value, self.linenum, self.current_col())

    def lex(self) -> str:
        tok: str = ""
        while (self.hasMoreChar()):
            c: str = self.nextChar()
            # handle comment // comment /* comment */
            if c == "/" and self.peek() == "/":
                while self.hasMoreChar() and self.peek() != "\n":
                    self.nextChar()
                continue
            # TODO: may benefit from better peek() eat()
            if c == "/" and self.peek() == "*":
                self.nextChar()
                while self.hasMoreChar():
                    if self.peek() == "*":
                        self.nextChar()
                        if self.peek() == "/":
                            self.nextChar()
                            break
                        continue
                    self.nextChar()
                continue
            if c == '"':
                while is_string(self.peek()):
                    c = self.nextChar()
                    tok += c
                if self.peek() != '"':
                    raise SyntaxError("missing quotes for string")
                self.nextChar()
                return self.spit_token(tokens.STRING, tok)
            # TODO: handle linenum and column for each token
            if c == '\n':
                self.linenum += 1
                self.last_newline_index = self.cursor
                continue
            if c == " " or c == '\t':
                continue
            if c in tokens.symbol_map:
                return self.spit_token(tokens.symbol_map[c], c)
            if c.isdigit():
                tok += c
                while self.peek().isdigit():
                    c = self.nextChar()
                    tok += c
                return self.spit_token(tokens.INTEGER, tok)
            if is_char(c):
                tok += c
                while is_char(self.peek()):
                    c = self.nextChar()
                    tok += c
                if tok in tokens.keyword_map:
                    return self.spit_token(tokens.keyword_map[tok], tok)
                return self.spit_token(tokens.IDENTIFIER, tok)
            raise SyntaxError(f"invalid char: {c}")
        return self.spit_token("EOF", "")
