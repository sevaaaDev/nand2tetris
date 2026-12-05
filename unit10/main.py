from lexer import Lexer
from parser import Parser
from codewriter import CodeWriter
from pathlib import Path
import argparse

def main():
    parse = argparse.ArgumentParser()
    parse.add_argument('files', nargs='+')
    args = parse.parse_args()

    files = args.files
    outfiles = [Path(f).with_suffix(".vm") for f in files]
    io_files = zip(files, outfiles)

    for i, o in io_files:
        with open(i) as input, open(o, "w") as output:
            lex = Lexer(input.read())
            c = CodeWriter(output)
            parse = Parser(lex, c)
            try:
                parse.main()
            except SyntaxError as e:
                linenum = parse.lastToken[2]
                col = parse.lastToken[3]
                print(f"{i}:{parse.lastToken[2]}:{parse.lastToken[3]}: syntax error")
                print(f"{linenum} | {lex.filestr.splitlines()[linenum-1]}")
                print("    " + " " * col + f"^ {str(e)}")
            except LookupError as e:
                print(f"{i}:{parse.lastToken[2]}:{parse.lastToken[3]}: {str(e)}")

main()
