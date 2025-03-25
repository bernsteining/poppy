from dataclasses import dataclass
from typing import Any

from rich.pretty import pprint
from token_type import Token, TokenType


class PoppyRuntimeError(BaseException):
    pass


@dataclass
class Expr:
    def dummy():
        pass


@dataclass
class Assign(Expr):
    name: Token
    value: Expr


@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Call(Expr):
    callee: Expr
    paren: Token
    arguments: list[Expr]


@dataclass
class Get(Expr):
    obj: Expr
    name: Token


@dataclass
class Grouping(Expr):
    expression: Expr


@dataclass
class Literal(Expr):
    value: Any


@dataclass
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr


@dataclass
class Set(Expr):
    obj: Expr
    name: Token
    value: Expr


@dataclass
class Super(Expr):
    keyword: Token
    method: Token


@dataclass
class This(Expr):
    keyworkd: Token


@dataclass
class Unary(Expr):
    operator: Token
    right: Expr


@dataclass
class Variable(Expr):
    name: Token


@dataclass
class Stmt:
    def dummy():
        pass


@dataclass
class Block(Stmt):
    statements: list[Stmt]


@dataclass
class Expression(Stmt):
    expression: Expr


@dataclass
class Function(Stmt):
    name: Token
    params: list[Token]
    body: list[Stmt]


@dataclass
class Class(Stmt):
    name: Token
    superclass: Variable
    methods: list[Function]


@dataclass
class If(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt


@dataclass
class Print(Stmt):
    expression: Expr


@dataclass
class Return(Stmt):
    keyword: Token
    value: Expr


@dataclass
class Variable(Stmt):
    name: Token
    initializer: Expr


@dataclass
class While(Stmt):
    condition: Expr
    body: Stmt


@dataclass
class Interpreter:
    def number_check(self, operator: Token, operand):
        raise RuntimeError(operator, "Operand must be a number.")

    def numbers_check(self, operator: Token, left, right):
        if isinstance(left, float) and isinstance(right, float):
            return True
        else:
            raise RuntimeError(operator, "Operands must be numbers.")
        # todo define our runtime error

    def evaluate(self, expr: Expr) -> Expr:
        # use pattern matching rather than visitor pattern ?
        match expr:
            case Literal(value=x):
                return x
            case Binary() as binary:
                return self.binary_expr(binary)
            case Grouping() as group:
                return self.group_expr(group)
            case Unary() as unary:
                return self.unary_expr(unary)

    def group_expr(self, expr: Grouping) -> Expr:
        return self.evaluate(expr.expression)

    def unary_expr(self, expr: Unary) -> Expr:
        right = self.evaluate(expr.right)

        match expr.operator._type:
            case TokenType.MINUS:
                if isinstance(right, float):
                    return -float(right)
                else:
                    raise RuntimeError(expr.operator, "Operand must be a number")
            case TokenType.BANG:
                return not bool(right)
        return None

    def binary_expr(self, expr: Binary):
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)

        match expr.operator._type:
            case TokenType.MINUS:
                self.numbers_check(expr.operator, left, right)
                return float(left) - float(right)
            case TokenType.SLASH:
                self.numbers_check(expr.operator, left, right)
                if float(right) == float(0):
                    raise RuntimeError("YOU CANNOT DIVIDE BY ZERO ARE YOU MAD")
                return float(left) / float(right)
            case TokenType.STAR:
                if isinstance(left, float) and isinstance(right, float):
                    return left * right
                elif isinstance(left, float) and isinstance(right, str):
                    return int(left) * right
                elif isinstance(left, str) and isinstance(right, float):
                    return int(right) * left
                else:
                    raise RuntimeError(
                        expr.operator, "Operands must be a number or a string."
                    )
            case TokenType.PLUS:
                if isinstance(left, float) and isinstance(right, float):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
            case TokenType.GREATER:
                # shall we allow string comparison? why not after all
                self.numbers_check(expr.operator, left, right)
                return float(left) > float(right)
            case TokenType.GREATER_EQUAL:
                self.numbers_check(expr.operator, left, right)
                return float(left) >= float(right)
            case TokenType.LESS:
                self.numbers_check(expr.operator, left, right)
                return float(left) < float(right)
            case TokenType.LESS_EQUAL:
                self.numbers_check(expr.operator, left, right)
                return float(left) <= float(right)
            case TokenType.EQUAL_EQUAL:
                return left == right
            case TokenType.EQUAL_REGEX:
                from re import search

                return bool(search(right, left))
            case TokenType.BANG_EQUAL:
                return left != right
            # todo add regex matching like in perl ?
        return None

    def expr_stmt(self, statement: Expression):
        return self.evaluate(statement.expression)

    def print_stmt(self, statement: Print):
        value = self.evaluate(statement.expression)
        pprint(value)

    # old interpret for unique expressions
    # def interpret(self, expression: Expr):
    #     if expression is None:
    #         print("nil")
    #     else:
    #         try:
    #             return self.evaluate(expression)
    #             # todo pretty print with rich
    #         except PoppyRuntimeError as error:
    #             print("hey " + error)
    #             # catch Poppy Runtime Error within Poppy ?

    def execute(self, statement: Stmt):
        match statement:
            case Print():
                self.print_stmt(statement)
            case Expression():
                value = self.expr_stmt(statement)
                return value

            # case Block:
            #     pass
            # case Expression:
            #     pass
            # case Function:
            #     pass
            # case Class:
            #     pass
            # case If:
            #     pass
            # case Print:
            #     pass
            # case Return:
            #     pass
            # case Variable:
            #     pass
            # case While:
            #     pass

    def interpret(self, statements: list[Stmt]):
        try:
            for statement in statements:
                return self.execute(statement)
        except RuntimeError as error:
            PoppyRuntimeError(f"nou: {error}")
