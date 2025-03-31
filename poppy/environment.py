from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Optional

from helpers import LOGGER
from token_type import Token


class EnvError(BaseException):
    """Poppy Sankooooh"""


@dataclass
class Env:
    enclosing: Optional["Env"] = None
    values: dict[str, Any] = field(default_factory=dict)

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

    # def __deepcopy__(self, memo):
    #     if id(self) in memo:
    #         return memo[id(self)]

    #     new_env = self.__class__.__new__(self.__class__)
    #     memo[id(self)] = new_env

    #     new_env.enclosing = deepcopy(self.enclosing, memo)
    #     new_env.values = deepcopy(self.values, memo)
    #     return new_env
