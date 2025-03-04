import sys
from dataclasses import dataclass
from pathlib import Path
from rich.console import Console
from scanner import Scanner

@dataclass
class Poppy:
    had_error: bool = False

    def run_file(self, file: Path):
        with open(file, "r") as f:
            code = f.read()
        run(code)

    def run(self, code):
        if self.had_error:
            exit()
        
        scanner = Scanner(source=code)
        tokens = scanner.scan_tokens()

        for token in scanner.tokens:
            print(token)
        
    def report(line: int, where: str, msg: str):
        print("[line " + line + "] Error" + where + ": " + message)
        self.had_error = true

    def error(self, line: int, msg: str):
        report(line, "", message)

    def repl(self):
            print("Poppy v1 interactive mode: (CTRL+C to quit)")
            console = Console()
            try:
                while True:
                    console.print(self.run(console.input()))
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