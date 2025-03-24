from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any

from token_type import Token


@dataclass
class Expr(ABC):
    @abstractmethod
    def accept(self, visitor):
        pass


@dataclass
class Assign(Expr):
    name: Token
    value: Expr

    def accept(self, visitor):
        visitor.visit_assign_expr(self)


@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr

    def accept(self, visitor):
        visitor.visit_binary_expr(self)


@dataclass
class Call(Expr):
    callee: Expr
    paren: Token
    arguments: list[Expr]

    def accept(self, visitor):
        visitor.visit_binary_expr(self)


@dataclass
class Get(Expr):
    obj: Expr
    name: Token

    def accept(self, visitor):
        visitor.visit_get_expr(self)


@dataclass
class Grouping(Expr):
    expression: Expr

    def accept(self, visitor):
        visitor.visit_grouping_expr(self)


@dataclass
class Literal(Expr):
    value: Any

    def accept(self, visitor):
        visitor.visit_literal_expr(self)


@dataclass
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr

    def accept(self, visitor):
        visitor.visit_logical_expr(self)


@dataclass
class Set(Expr):
    obj: Expr
    name: Token
    value: Expr

    def accept(self, visitor):
        visitor.visit_set_expr(self)


@dataclass
class Super(Expr):
    keyword: Token
    method: Token

    def accept(self, visitor):
        visitor.visit_super_expr(self)


@dataclass
class This(Expr):
    keyworkd: Token

    def accept(self, visitor):
        visitor.visit_this_expr(self)


@dataclass
class Unary(Expr):
    operator: Token
    right: Expr

    def accept(self, visitor):
        visitor.visit_unary_expr(self)


@dataclass
class Variable(Expr):
    name: Token

    def accept(self, visitor):
        visitor.visit_variable_expr(self)


@dataclass
class Stmt(ABC):
    @abstractmethod
    def accept(self, visitor):
        pass


@dataclass
class Block(Stmt):
    statements: list[Stmt]

    def accept(self, visitor):
        visitor.visit_block_stmt(self)


@dataclass
class Expression(Stmt):
    expression: Expr

    def accept(self, visitor):
        visitor.visit_expression_stmt(self)


@dataclass
class Function(Stmt):
    name: Token
    params: list[Token]
    body: list[Stmt]

    def accept(self, visitor):
        visitor.visit_function_stmt(self)


@dataclass
class Class(Stmt):
    name: Token
    superclass: Variable
    methods: list[Function]

    def accept(self, visitor):
        visitor.visit_class_stmt(self)


@dataclass
class If(Stmt):
    condition: Expr
    then_branch: Stmt
    else_branch: Stmt

    def accept(self, visitor):
        visitor.visit_if_stmt(self)


@dataclass
class Print(Stmt):
    expression: Expr

    def accept(self, visitor):
        visitor.visit_print_stmt(self)


@dataclass
class Return(Stmt):
    keyword: Token
    value: Expr

    def accept(self, visitor):
        visitor.visit_return_stmt(self)


@dataclass
class Variable(Stmt):
    name: Token
    initializer: Expr

    def accept(self, visitor):
        visitor.visit_variable_stmt(self)


@dataclass
class While(Stmt):
    condition: Expr
    body: Stmt

    def accept(self, visitor):
        visitor.visit_while_stmt(self)
