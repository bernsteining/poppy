import sys
from dataclasses import dataclass
from parser import Parser
from pathlib import Path

from rich.console import Console
from rich.pretty import pprint

from interpreter import Interpreter
from scanner import Scanner


@dataclass
class Poppy:
    had_error: bool = False
    had_runtime_error: bool = False
    interpreter = Interpreter()

    def run(self, code):
        if self.had_error:
            exit()
        if self.had_runtime_error:
            exit()

        scanner = Scanner(source=code)
        tokens = scanner.scan_tokens()
        pprint(tokens)
        parser = Parser(tokens=tokens)
        expression = parser.parse()
        self.interpreter.interpret(expression)

        if self.had_error:
            return

    def run_file(self, file: Path):
        with open(file, "r") as f:
            code = f.read()
        self.run(code)

    def report(self, line: int, where: str, msg: str):
        print("[line " + line + "] Error" + where + ": " + self.msg)
        self.had_error = True

    def error(self, line: int, msg: str):
        self.report(line, "", self.msg)

    def repl(self):
        print("Poppy v1 interactive mode: (CTRL+C to quit)")
        console = Console()
        try:
            while True:
                self.run(console.input())
        except KeyboardInterrupt:
            print("Ciao !")
            exit()


def main():
    args = sys.argv
    poppy = Poppy()
    if len(args) > 2:
        print("Usage: poppy [script path]")
    elif len(args) == 2:
        poppy.run_file(args[1])
    else:
        poppy.repl()


main()
