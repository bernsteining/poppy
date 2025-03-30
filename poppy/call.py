from dataclasses import dataclass
from typing import Any


@dataclass
class PoppyCallable:
    def arity(self):
        pass

    def call(self, interpreter, args: list[Any]):
        pass

    def to_string(self):
        pass
