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
