import parso

def valid(source):
    grammar = parso.load_grammar(version='3.8')
    return not list(grammar.iter_errors(grammar.parse(source)))

def actual():
    return valid('x: Tuple[int, ...] = a,*b,c')

def control():
    return valid('x: Tuple[int, ...] = (a,*b,c)')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
