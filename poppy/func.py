from dataclasses import dataclass
from typing import Any

from call import PoppyCallable
from environment import Env
from ret import ReturnException


@dataclass
class PoppyFunction(PoppyCallable):
    # Function type from interpreter.py
    declaration: Any

    def call(self, interpreter, args):
        env = Env(enclosing=interpreter.globalz)
        params = self.declaration.params
        for param, arg in zip(params, args):
            env.define(param.lexeme, arg)
        try:
            interpreter.block_stmt(self.declaration.body, env)
        except ReturnException as r:
            return r.value
        return None

    def arity(self) -> int:
        return len(self.declaration.params)

    def to_string(self) -> str:
        return f"<fn {self.declaration.name.lexeme}>"
