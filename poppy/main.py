import sys
from dataclasses import dataclass
from parser import Parser
from pathlib import Path

from helpers import LOGGER
from interpreter import Interpreter, PoppyRuntimeError
from rich.console import Console
from rich.pretty import pprint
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

        LOGGER.debug(tokens)
        parser = Parser(tokens=tokens)
        statements = parser.parse()
        LOGGER.debug(statements)
        if self.had_error:
            return
        return self.interpreter.interpret(statements)

    def run_file(self, file: Path):
        with open(file, "r") as f:
            code = f.read()
        self.run(code)

    def report(self, line: int, where: str, msg: str):
        print(f"[line {line}] Error :  {self.msg}")
        self.had_error = True

    def error(self, line: int, msg: str):
        self.report(line, "", self.msg)

    def repl(self):
        print("Poppy v1 interactive mode: (CTRL+C to quit)")
        console = Console()
        while True:
            try:
                pprint(self.run(console.input()))
                LOGGER.debug(self.interpreter.env)
            except KeyboardInterrupt:
                print("Ciao !")
                exit()
            except PoppyRuntimeError as e:
                LOGGER.error(e)


def main():
    args = sys.argv
    poppy = Poppy()
    # todo handle args for logs levels
    if len(args) > 2:
        print("Usage: poppy [script path]")
    elif len(args) == 2:
        poppy.run_file(args[1])
    else:
        poppy.repl()


main()
