from dataclasses import dataclass


@dataclass
class PoppyCallable:
    def arity(self):
        pass

    def call(self, interpreter, args: list):
        pass

    def to_string(self):
        pass
