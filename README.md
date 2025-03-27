# Poppy

Reading https://craftinginterpreters.com/ and implementing it in Python.

## run it

```sh
uv venv myvenv
source myvenv/bin/activate
python src/poppy.py
```

## run tests

```sh
pytest \
--cov poppy
--cov-report term-missing \
tests/poppy_tests.py -vv
```

## how it works

example with: `1+2+3` in the REPL

* [scanner](poppy/scanner.py) read the source code and scans tokens : 
```
[Token(_type=<TokenType.NUMBER: 23>, lexeme='1', literal=1.0, line=1), Token(_type=<TokenType.PLUS: 8>, 
lexeme='+', literal=None, line=1), Token(_type=<TokenType.NUMBER: 23>, lexeme='2', literal=2.0, line=1),
Token(_type=<TokenType.PLUS: 8>, lexeme='+', literal=None, line=1), Token(_type=<TokenType.NUMBER: 23>,
lexeme='3', literal=3.0, line=1), Token(_type=<TokenType.EOF: 40>, lexeme='', literal=None, line=1)]
```
* then the [parser](poppy/parser.py) parses the tokens to give us expressions wrapped into statements
```
[Expression(expression=Binary(left=Binary(left=Literal(value=1.0), operator=Token(_type=<TokenType.PLUS:
8>, lexeme='+', literal=None, line=1), right=Literal(value=2.0)), operator=Token(_type=<TokenType.PLUS:
8>, lexeme='+', literal=None, line=1), right=Literal(value=3.0)))]
```
* which are then interpreted by the [interpreter](poppy/interpreter.py)
```
6.0
```

## NB

If you plan to read the book and implement the interpreter in Python, make sure not to follow the author's visitor design pattern when he does. Makes sense in Java since it's OOP but it doesn't in Python.