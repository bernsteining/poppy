from dataclasses import dataclass, field

from helpers import LOGGER
from interpreter import (
    Assign,
    Binary,
    Block,
    Call,
    Class,
    Expr,
    Expression,
    Function,
    Grouping,
    If,
    Literal,
    Logical,
    Print,
    Return,
    Stmt,
    Unary,
    Var,
    Variable,
    While,
)
from token_type import Token, TokenType


class ParseError(BaseException):
    pass


@dataclass
class Parser:
    tokens: list[Token] = field(default_factory=list)
    current: int = 0

    # iter utils

    def peek(self) -> Token:
        return self.tokens[self.current]

    def previous(self) -> Token:
        return self.tokens[self.current - 1]

    def is_end(self):
        return self.peek()._type == TokenType.EOF

    def advance(self) -> Token:
        if not self.is_end():
            self.current += 1
        return self.previous()

    def report(self, line: int, where: str, msg: str):
        LOGGER.error(f"[line {line}] Error {where}: {msg}")
        self.had_error = True

    def error(self, token: Token, message: str):
        # todo how to call Poppy's report function here?
        if token._type == TokenType.EOF:
            self.report(token.line, " at end ", message)
        else:
            self.report(token.line, " at '" + token.lexeme + "'", message)

    def consume(self, _type: TokenType, message: str):
        if self.check(_type):
            return self.advance()

        return self.error(self.peek(), message)

    def check(self, _type: TokenType):
        return False if self.is_end() else self.peek()._type == _type

    def match(self, token_types: list[TokenType]):
        for token_type in token_types:
            if self.check(token_type):
                self.advance()
                return True
        return False

    def synchronize(self):
        self.advance()

        while self.is_end():
            if self.previous()._type == TokenType.SEMICOLON:
                return

            match self.peek()._type:
                case TokenType.CLASS:
                    pass
                case TokenType.FUN:
                    pass
                case TokenType.VAR:
                    pass
                case TokenType.FOR:
                    pass
                case TokenType.IF:
                    pass
                case TokenType.WHILE:
                    pass
                case TokenType.PRINT:
                    pass
                case TokenType.RETURN:
                    pass
                    return

            self.advance()

    # rules handling

    # our rules
    # expression → equality ;
    # equality   → comparison ( ( "!=" | "==" ) comparison )* ;
    # comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
    # term       → factor ( ( "-" | "+" ) factor )* ;
    # factor     → unary ( ( "/" | "*" ) unary )* ;
    # unary      → ( "!" | "-" ) unary
    #            | primary ;
    # primary    → NUMBER | STRING | "true" | "false" | "nil" | "(" expression ")" ;

    def primary(self) -> Expr:
        """
        primary → NUMBER | STRING | "true" | "false" | "nil" | "(" expression ")" ;
        """
        if self.match([TokenType.FALSE]):
            return Literal(value=False)

        if self.match([TokenType.TRUE]):
            return Literal(value=True)

        if self.match([TokenType.NIL]):
            return Literal(value=None)

        if self.match([TokenType.NUMBER, TokenType.STRING]):
            return Literal(value=self.previous().literal)

        if self.match([TokenType.IDENTIFIER]):
            return Variable(self.previous())

        if self.match([TokenType.LEFT_PAREN]):
            expr = self.expression()
            self.consume(TokenType.RIGHT_PAREN, "Expect ')' after expression.")
            return Grouping(expr)

        # raise self.error(self.peek(), "Expected expression.")

    def finish_call(self, callee: Expr) -> Call:
        arguments = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(arguments) >= 255:
                    self.error(self.peek(), "Can't have more than 255 arguments.")
                arguments.append(self.expression())
                if not self.match([TokenType.COMMA]):
                    break

        paren = self.consume(TokenType.RIGHT_PAREN, "Expect ')' after arguments.")
        return Call(callee, paren, arguments)

    def call(self) -> Expr:
        """
        call      → primary ( "(" arguments? ")" )* ;
        arguments → expression ( "," expression )* ;
        """
        expr = self.primary()

        while True:
            if self.match([TokenType.LEFT_PAREN]):
                expr = self.finish_call(expr)
            else:
                break
        return expr

    def unary(self) -> Expr:
        """
        unary          → ( "!" | "-" ) unary
        """
        if self.match([TokenType.BANG, TokenType.MINUS]):
            operator: Token = self.previous()
            right: Expr = self.unary()
            return Unary(operator, right)

        return self.call()

    def and_(self):
        """
        logic_and → equality ( "and" equality )* ;
        """
        expr = self.equality()

        while self.match([TokenType.AND]):
            operator = self.previous()
            right = self.equality()
            expr = Logical(expr, operator, right)

        return expr

    def or_(self):
        """
        logic_or → logic_and ( "or" logic_and )* ;
        """
        expr = self.and_()

        while self.match([TokenType.OR]):
            operator = self.previous()
            right = self.and_()
            expr = Logical(expr, operator, right)

        return expr

    def assignment(self) -> Expr:
        """
        assignment → IDENTIFIER "=" assignment | logic_or ;
        """
        expr = self.or_()

        if self.match([TokenType.EQUAL]):
            equals = self.previous()
            value = self.assignment()

            if isinstance(expr, Variable):
                return Assign(expr.name, value)

            self.error(equals, "Invalid assignment target.")

        return expr

    def expression(self) -> Expr:
        """
        expression → equality ;
        """
        return self.assignment()

    def factor(self) -> Expr:
        """
        factor → unary ( ( "/" | "*" ) unary )* ;
        """
        expr: Expr = self.unary()

        while self.match([TokenType.SLASH, TokenType.STAR]):
            operator: Token = self.previous()
            right: Expr = self.unary()
            expr = Binary(expr, operator, right)

        return expr

    def term(self) -> Expr:
        """
        term → factor ( ( "-" | "+" ) factor )* ;
        """
        expr: Expr = self.factor()

        while self.match([TokenType.MINUS, TokenType.PLUS]):
            operator: Token = self.previous()
            right: Expr = self.factor()
            expr = Binary(expr, operator, right)

        return expr

    def comparison(self) -> Expr:
        """
        comparison → term ( ( ">" | ">=" | "<" | "<=" ) term )* ;
        """
        expr: Expr = self.term()

        while self.match(
            [
                TokenType.GREATER,
                TokenType.GREATER_EQUAL,
                TokenType.LESS,
                TokenType.LESS_EQUAL,
            ]
        ):
            operator: Token = self.previous()
            right: Expr = self.term()
            expr: Expr = Binary(expr, operator, right)

        return expr

    def equality(self) -> Expr:
        """
        equality → comparison ( ( "!=" | "==" | "=~" ) comparison )* ;
        """
        expr: Expr = self.comparison()

        while self.match(
            [TokenType.BANG_EQUAL, TokenType.EQUAL_EQUAL, TokenType.EQUAL_REGEX]
        ):
            operator: Token = self.previous()
            right: Expr = self.comparison()
            expr: Expr = Binary(expr, operator, right)

        return expr

    def print_stmt(self):
        value = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return Print(value)

    def expr_stmt(self):
        expr = self.expression()
        self.consume(TokenType.SEMICOLON, "Expect ';' after value.")
        return Expression(expr)

    def block_stmt(self) -> list[Stmt]:
        statements = []

        while not self.check(TokenType.RIGHT_BRACE) and not self.is_end():
            statements.append(self.declaration())

        self.consume(TokenType.RIGHT_BRACE, "Expect '}' after block.")
        return statements

    def if_stmt(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'if'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after if condition.")

        then_branch = self.statement()
        else_branch = None

        if self.match([TokenType.ELSE]):
            else_branch = self.statement()

        return If(condition, then_branch, else_branch)

    def while_stmt(self):
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'while'.")
        condition = self.expression()
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after condition.")
        body = self.statement()
        return While(condition, body)

    def for_stmt(self):
        """Desugar for loops into while loops ehe"""
        self.consume(TokenType.LEFT_PAREN, "Expect '(' after 'for'.")

        initializer: Stmt | None = None
        if self.match([TokenType.VAR]):
            initializer = self.var_declaration()
        else:
            initializer = self.expr_stmt()

        condition: Stmt | None = (
            self.expression() if not self.check(TokenType.SEMICOLON) else None
        )
        self.consume(TokenType.SEMICOLON, "Expect ';' after loop condition.")

        increment: Expr | None = (
            self.expression() if not self.check(TokenType.RIGHT_PAREN) else None
        )
        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after for clauses.")

        body = self.statement()

        if increment:
            body = Block(statements=[body, Expression(increment)])

        if condition is None:
            condition = Literal(value=True)
        body = While(condition, body)

        if initializer is not None:
            body = Block(statements=[initializer, body])

        return body

    def return_stmt(self) -> Return:
        keyword = self.previous()
        value = None
        if not self.check(TokenType.SEMICOLON):
            value = self.expression()

        self.consume(TokenType.SEMICOLON, "Expect ';' after return value.")
        return Return(keyword, value)

    def statement(self) -> Stmt:
        # is this rewritable with pattern matching?
        if self.match([TokenType.PRINT]):
            return self.print_stmt()
        if self.match([TokenType.WHILE]):
            return self.while_stmt()
        if self.match([TokenType.LEFT_BRACE]):
            return Block(self.block_stmt())
        if self.match([TokenType.IF]):
            return self.if_stmt()
        if self.match([TokenType.FOR]):
            return self.for_stmt()
        if self.match([TokenType.RETURN]):
            return self.return_stmt()
        else:
            return self.expr_stmt()

    def var_declaration(self):
        name = self.consume(TokenType.IDENTIFIER, "Expect variable name.")

        initializer = None
        if self.match([TokenType.EQUAL]):
            initializer = self.expression()

        self.consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return Var(name, initializer)

    def function(self, kind: str) -> Function:
        name = self.consume(TokenType.IDENTIFIER, f"Expected {kind} name.")
        self.consume(TokenType.LEFT_PAREN, f"Expect '(' after {kind} name.")
        params = []
        if not self.check(TokenType.RIGHT_PAREN):
            while True:
                if len(params) >= 255:
                    self.error(self.peek(), "Can't have more than 255 parameters.")
                params.append(
                    self.consume(TokenType.IDENTIFIER, "Expect parameter name.")
                )
                if not self.match([TokenType.COMMA]):
                    break

        self.consume(TokenType.RIGHT_PAREN, "Expect ')' after parameters.")
        self.consume(TokenType.LEFT_BRACE, f"Expect '{{' before {kind} body.")
        body = self.block_stmt()
        return Function(name, params, body)

    def declaration(self):
        try:
            if self.match([TokenType.FUN]):
                return self.function("function")
            if self.match([TokenType.VAR]):
                return self.var_declaration()
            return self.statement()
        except ParseError:
            self.synchronize()

    def parse(self):
        declarations = []
        while not self.is_end():
            declarations.append(self.declaration())
        return declarations

    # final statement rules
    # program     → declaration* EOF ;
    #
    # declaration → varDecl
    #             | statement ;
    #
    # statement   → exprStmt
    #             | printStmt ;
    #
    # varDecl     → "var" IDENTIFIER ( "=" expression )? ";" ;
    #
    # primary     → "true" | "false" | "nil"
    #             | NUMBER | STRING
    #             | "(" expression ")"
    #             | IDENTIFIER ;
