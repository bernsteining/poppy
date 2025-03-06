from abc import abstractmethod
from dataclasses import dataclass

from expressions import Binary, Expr, Grouping, Literal, Unary
from token_type import Token, TokenType


class PoppyRuntimeError(Exception):
    pass


@dataclass
class Interpreter:
    def number_check(self, operator: Token, operand):
        raise RuntimeError(operator, "Operand must be a number.")

    def numbers_check(self, operator: Token, left, right):
        if isinstance(float, left) and isinstance(float, right):
            return
        raise RuntimeError(operator, "Operands must be numbers.")
        # todo define our runtime error

    @abstractmethod
    def visit_literal_expr(self, expr: Literal):
        return expr.value

    @abstractmethod
    def evaluate(self, expr: Expr):
        expr.accept(self)

    @abstractmethod
    def visit_group_expr(self, expr: Grouping):
        return self.evaluate(expr.expression)

    @abstractmethod
    def visit_unary_expr(self, expr: Unary):
        right = self.evaluate(expr.right)

        match expr.operator._type:
            case TokenType.MINUS:
                if isinstance(float, right):
                    return -float(right)
                else:
                    raise RuntimeError(expr.operator, "Operand must be a number")
            case TokenType.BANG:
                return not bool(right)
        return None

    @abstractmethod
    def visit_binary_expr(self, expr: Binary):
        left = self.evaluate(expr.left)
        right = self.evaluate(expr.right)

        match expr.operator._type:
            case TokenType.MINUS:
                self.numbers_check(expr.operator, left, right)
                return float(expr.right) - float(expr.right)
            case TokenType.SLASH:
                self.numbers_check(expr.operator, left, right)
                return float(expr.left) / float(expr.right)
            case TokenType.STAR:
                if isinstance(left, float) and isinstance(right, float):
                    return left + right
                if (
                    isinstance(left, str)
                    and isinstance(right, str)
                    or isinstance(left, int)
                    and isinstance(right, str)
                ):
                    return left + right
            case TokenType.PLUS:
                if isinstance(left, float) and isinstance(right, float):
                    return left + right
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
            case TokenType.GREATER:
                # shall we allow string comparison? why not after all
                self.numbers_check(expr.operator, left, right)
                self.numbers_check(
                    expr.operator,
                )
                return float(left) > float(right)
            case TokenType.GREATER_EQUAL:
                self.numbers_check(expr.operator, left, right)
                return float(left) >= float(right)
            case TokenType.LESS:
                self.numbers_check(expr.operator, left, right)
                return float(left) < float(right)
            case TokenType.LESS_EQUAL:
                self.numbers_check(expr.operator, left, right)
                float(left) <= float(right)
        return None

    @abstractmethod
    def interpret(self, expression: Expr):
        try:
            value = self.evaluate(expression)
            print(str(value))
            # todo pretty print with rich
        except PoppyRuntimeError as error:
            print("hey " + error)
            # catch Poppy Runtime Error within Poppy ?
