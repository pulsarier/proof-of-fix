import parso

def valid(source):
    grammar = parso.load_grammar(version='3.8')
    return not list(grammar.iter_errors(grammar.parse(source)))

def actual():
    return valid('def outer(param):\n    def inner():\n        nonlocal param\n        param = 10\n')

def control():
    return valid('def outer():\n    param = 20\n    def inner():\n        nonlocal param\n        param = 10\n')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
