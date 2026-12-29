from pyparsing import QuotedString

def decode(text):
    return QuotedString('"', esc_char='\\').parse_string(text)[0]

def actual():
    return all(decode(s) == 'A' for s in (r'"\101"', r'"\x41"', r'"\u0041"'))

def control():
    return decode(r'"\x42"') == 'B'

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
