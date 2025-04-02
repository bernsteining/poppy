from dataclasses import dataclass, field
from typing import Any, Optional

from helpers import LOGGER
from rich.pretty import pprint
from token_type import Token


class EnvError(BaseException):
    """Poppy Sankooooh"""


@dataclass
class Env:
    enclosing: Optional["Env"] = None
    values: dict[str, Any] = field(default_factory=dict)

    # def __iter__(self):

    def debug(self):
        envs = [self.values]
        env = self.enclosing
        while env:
            envs.append(env.values)
            env = env.enclosing
        pprint(envs)

    def define(self, name: str, value: Any):
        self.values.update({name: value})

    def get(self, name: Token):
        if name.lexeme in self.values.keys():
            return self.values[name.lexeme]

        if self.enclosing is not None:
            return self.enclosing.get(name)

        raise EnvError(name, f"Undefined variable '{name.lexeme}'.")

    def assign(self, name: Token, value: Any):
        if name.lexeme in self.values.keys():
            self.values.update({name.lexeme: value})
            return

        if self.enclosing is not None:
            self.enclosing.assign(name, value)
            return

        raise EnvError(name, f"Undefined variable '{name.lexeme}'.")

    def ancestor(self, distance: int):
        env = self
        for j in range(0, distance):
            env = env.enclosing
        return env

    def assign_at(self, distance: int, name: Token, value: Any):
        self.ancestor(distance).values.update({name.lexeme: value})

    def get_at(self, distance: int, name: str):
        return self.ancestor(distance).values.get(name)
