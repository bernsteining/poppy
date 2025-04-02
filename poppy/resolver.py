from collections import deque
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any

from helpers import LOGGER
from interpreter import (
    Assign,
    Binary,
    Block,
    Call,
    Expression,
    Function,
    Grouping,
    If,
    Literal,
    Logical,
    Print,
    Return,
    Unary,
    Var,
    Variable,
    While,
)
from token_type import Token

# todo maybe we can resolve most of our dataclasses with a custom decorator ?


class FunctionType(Enum):
    NONE = auto()
    FUNCTION = auto()


@dataclass
class Resolver:
    # Interpreter from interpreter.py
    interpreter: Any
    scopes: deque[dict[str, bool]] = field(default_factory=deque)
    current_function = FunctionType.NONE

    def begin_scope(self):
        self.scopes.append({})

    def end_scope(self):
        self.scopes.pop()

    def resolve(self, statement):
        match statement:
            case list() as statements:
                for statement in statements:
                    self.resolve(statement)
            case Assign():
                self.resolve_assign_expr(statement)
            case Binary():
                self.resolve_binary_expr(statement)
            case Block():
                self.begin_scope()
                self.resolve(statement.statements)
                self.end_scope()
            case Call():
                self.resolve_call_expr(statement)
            case Expression():
                self.resolve_expression_stmt(statement)
            case Function():
                self.resolve_function_stmt(statement)
            case Grouping():
                self.resolve_grouping_expr(statement)
            case If():
                self.resolve_if_stmt(statement)
            case Literal():
                self.resolve_literal_expr(statement)
            case Logical():
                self.resolve_logical_expr(statement)
            case Print():
                self.resolve_print_stmt(statement)
            case Return():
                self.resolve_return_stmt(statement)
            case Unary():
                self.resolve_unary_expr(statement)
            case Var():
                self.resolve_var_stmt(statement)
            case Variable():
                self.resolve_variable_expr(statement)
            case While():
                self.resolve_while_stmt(statement)

    def declare(self, name: Token):
        if len(self.scopes) == 0:
            return
        scope = self.scopes[-1]
        if name.lexeme in scope.keys():
            LOGGER.error("Already a variable with this name in this scope.")
        scope.update({name.lexeme: False})

    def define(self, name: Token):
        if len(self.scopes) == 0:
            return
        self.scopes[-1].update({name.lexeme: True})

    def resolve_var_stmt(self, stmt):
        self.declare(stmt.name)
        if stmt.initializer is not None:
            self.resolve(stmt.initializer)
        self.define(stmt.name)

    def resolve_local(self, expr, name: Token):
        for index, scope in enumerate(reversed(self.scopes)):
            if name.lexeme in scope.keys():
                self.interpreter.resolve(expr, index)

    def resolve_variable_expr(self, expr):
        if len(self.scopes) != 0 and not self.scopes[-1].get(expr.name.lexeme):
            LOGGER.error("Can't read local variable in its own initializer.")
            LOGGER.error(expr.name.lexeme)
        self.resolve_local(expr, expr.name)

    def resolve_assign_expr(self, expr):
        self.resolve(expr.value)
        self.resolve_local(expr, expr.name)

    def resolve_function_stmt(self, stmt):
        self.declare(stmt.name)
        self.define(stmt.name)

        self.resolve_function_function(stmt, FunctionType.FUNCTION)

    def resolve_function_function(self, function, function_type: FunctionType):
        enclosing_function: FunctionType = self.current_function
        self.current_function = function_type

        self.begin_scope()
        for param in function.params:
            self.declare(param)
            self.define(param)

        self.resolve(function.body)
        self.end_scope()

        self.current_function = enclosing_function

    def resolve_expression_stmt(self, stmt):
        self.resolve(stmt.expression)

    def resolve_if_stmt(self, stmt):
        self.resolve(stmt.condition)
        self.resolve(stmt.then_branch)
        if stmt.else_branch is not None:
            self.resolve(stmt.else_branch)

    def resolve_print_stmt(self, stmt):
        self.resolve(stmt.expression)

    def resolve_return_stmt(self, stmt):
        if self.current_function == FunctionType.NONE:
            LOGGER.error("Can't return from top-level code.")
        if stmt.value is not None:
            self.resolve(stmt.value)

    def resolve_while_stmt(self, stmt):
        self.resolve(stmt.condition)
        self.resolve(stmt.body)

    def resolve_binary_expr(self, expr):
        self.resolve(expr.left)
        self.resolve(expr.right)

    def resolve_call_expr(self, expr):
        self.resolve(expr.callee)

        for arg in expr.arguments:
            self.resolve(arg)

    def resolve_grouping_expr(self, expr):
        self.resolve(expr.expression)

    def resolve_literal_expr(self, expr):
        pass

    def resolve_logical_expr(self, expr):
        self.resolve(expr.right)
        self.resolve(expr.left)

    def resolve_unary_expr(self, expr):
        self.resolve(expr.right)
