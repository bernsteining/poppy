from dataclasses import dataclass

from rich.pretty import pprint

from expressions import Binary, Expr, Grouping, Literal, Unary
from token_type import Token, TokenType


class PoppyRuntimeError(BaseException):
    pass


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
            case TokenType.BANG_EQUAL:
                return left != right
            # todo add regex matching like in perl ?
        return None

    def interpret(self, expression: Expr):
        if expression is None:
            print("nil")
        else:
            try:
                value = self.evaluate(expression)
                pprint(str(value))
                # todo pretty print with rich
            except PoppyRuntimeError as error:
                print("hey " + error)
                # catch Poppy Runtime Error within Poppy ?
