import parso

def valid(source):
    grammar = parso.load_grammar(version='3.8')
    return not list(grammar.iter_errors(grammar.parse(source, error_recovery=True)))

def actual():
    return valid('from hashlib import (\n    md5,\n    sha256,\n)\n')

def control():
    return valid('from hashlib import (\n    md5,\n    sha256\n)\n')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
