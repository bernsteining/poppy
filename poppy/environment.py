from dataclasses import dataclass, field
from typing import Any

from token_type import Token


@dataclass
class Env:
    values: dict[str, Any] = field(default_factory=dict)

    def define(self, name: str, value: Any):
        self.values.update({name: value})

    def get(self, name: Token):
        if name.lexeme in self.values.keys():
            return self.values[name.lexeme]

        raise RuntimeError(name, f"Undefined variable '{name.lexeme}'.")

    def assign(self, name: Token, value: Any):
        if name.lexeme in self.values.keys():
            self.values.update({name.lexeme: value})
            return

        raise RuntimeError(name, f"Undefined variable '{name.lexeme}'.")
