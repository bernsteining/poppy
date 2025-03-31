from copy import deepcopy
from dataclasses import dataclass, field
from time import time
from typing import Any

from call import PoppyCallable
from environment import Env, EnvError
from func import PoppyFunction
from helpers import LOGGER
from ret import ReturnException
from rich.pretty import pprint
from token_type import Token, TokenType


class PoppyRuntimeError(BaseException):
    """Poppy Sankooooh"""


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
class Var(Stmt):
    name: Token
    initializer: Expr


@dataclass
class While(Stmt):
    condition: Expr
    body: Stmt


@dataclass
class Interpreter:
    globalz: Env = field(default_factory=Env)
    env: Env | None = None

    def __post_init__(self):
        self.env = self.globalz
        clock = PoppyCallable()
        clock.arity = lambda: 0
        clock.call = lambda interpreter, args: round(time() * 1000)
        clock.to_string = lambda: "<native fn>"
        self.globalz.define("clock", clock)

    def number_check(self, operator: Token, operand):
        raise PoppyRuntimeError(operator, "Operand must be a number.")

    def numbers_check(self, operator: Token, left, right):
        if isinstance(left, float) and isinstance(right, float):
            return True
        else:
            raise PoppyRuntimeError(operator, "Operands must be numbers.")
        # todo define our runtime error

    def evaluate(self, expr: Expr) -> Expr:
        match expr:
            case Literal(value=x):
                return x
            case Binary():
                return self.binary_expr(expr)
            case Grouping():
                return self.group_expr(expr)
            case Unary():
                return self.unary_expr(expr)
            case Variable():
                return self.variable_expr(expr)
            case Assign():
                return self.assign_expr(expr)
            case Logical():
                return self.logical_expr(expr)
            case Call():
                return self.call_expr(expr)

    def call_expr(self, expr: Call) -> Expr:
        callee = self.evaluate(expr.callee)
        arguments = [self.evaluate(arg) for arg in expr.arguments]

        if not isinstance(callee, PoppyCallable):
            raise PoppyRuntimeError(expr.paren, "Can only call functions and classes.")

        if callee.arity() != len(arguments):
            raise PoppyRuntimeError(
                expr.paren,
                f"Expected {callee.arity()} arguments but got {len(arguments)}.",
            )

        return callee.call(self, arguments)

    def logical_expr(self, expr: Logical) -> Expr:
        left = self.evaluate(expr.left)

        if expr.operator._type == TokenType.OR:
            if left:
                return left
        else:
            if not left:
                return left
        return self.evaluate(expr.right)

    def group_expr(self, expr: Grouping) -> Expr:
        return self.evaluate(expr.expression)

    def unary_expr(self, expr: Unary) -> Expr:
        right = self.evaluate(expr.right)

        match expr.operator._type:
            case TokenType.MINUS:
                if isinstance(right, float):
                    return -float(right)
                else:
                    raise PoppyRuntimeError(expr.operator, "Operand must be a number")
            case TokenType.BANG:
                return not bool(right)
        return None

    def variable_expr(self, expr: Variable):
        return self.env.get(expr.name)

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
                    raise PoppyRuntimeError("YOU CANNOT DIVIDE BY ZERO ARE YOU MAD")
                return float(left) / float(right)
            case TokenType.STAR:
                if isinstance(left, float) and isinstance(right, float):
                    return left * right
                elif isinstance(left, float) and isinstance(right, str):
                    return int(left) * right
                elif isinstance(left, str) and isinstance(right, float):
                    return int(right) * left
                else:
                    raise PoppyRuntimeError(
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
        return None

    def assign_expr(self, expr: Assign):
        value = self.evaluate(expr.value)
        self.env.assign(expr.name, value)
        return value

    # stmts

    def expr_stmt(self, statement: Expression):
        return self.evaluate(statement.expression)

    def print_stmt(self, statement: Print):
        value = self.evaluate(statement.expression)
        pprint(value)

    def var_stmt(self, statement: Var):
        value: Any = None
        if statement.initializer is not None:
            value = self.evaluate(statement.initializer)

        self.env.define(statement.name.lexeme, value)

    def block_stmt(self, statements: list[Stmt], env: Env):
        previous = self.env
        try:
            self.env = env

            for statement in statements:
                self.execute(statement)
        finally:
            self.env = previous

    def if_stmt(self, stmt: If):
        if self.evaluate(stmt.condition):
            self.execute(stmt.then_branch)
        elif stmt.else_branch is not None:
            self.execute(stmt.else_branch)

    def while_stmt(self, stmt: While):
        while self.evaluate(stmt.condition):
            self.execute(stmt.body)

    def function_stmt(self, stmt: Function):
        function = PoppyFunction(declaration=stmt)
        self.env.define(stmt.name.lexeme, function)

    def return_stmt(self, stmt: Return):
        value = None
        if stmt.value is not None:
            value = self.evaluate(stmt.value)
        raise ReturnException(f"NOU : {value}", value=value)

    def execute(self, statement: Stmt):
        match statement:
            case Print():
                self.print_stmt(statement)
            case While():
                self.while_stmt(statement)
            case Expression():
                return self.expr_stmt(statement)
            case Var():
                self.var_stmt(statement)
            case Block():
                self.block_stmt(statement.statements, Env(enclosing=self.env))
            case If():
                self.if_stmt(statement)
            case Function():
                self.function_stmt(statement)
            case Return():
                self.return_stmt(statement)
            # case Class:
            #     pass

    def interpret(self, things: list[Stmt | Expr]):
        try:
            for thing in things:
                self.execute(thing)
        except (PoppyRuntimeError, EnvError) as error:
            raise PoppyRuntimeError(f"nou: {error}")
