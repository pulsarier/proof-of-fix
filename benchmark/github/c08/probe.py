from pyparsing import ParserElement, QuotedString

def matches(delimiter, text, expected):
    original = ParserElement.DEFAULT_WHITE_CHARS
    try:
        ParserElement.set_default_whitespace_chars('')
        parser = QuotedString(delimiter, multiline=True)
        return parser.search_string(text).as_list() == [[expected]]
    finally:
        ParserElement.set_default_whitespace_chars(original)

def actual():
    return matches('\n;', 'lsjdf \n;Hi \n m;um!\n; sldjf', 'Hi \n m;um!')

def control():
    return matches(';', 'lsjdf ;Hi \n mum!; sldjf', 'Hi \n mum!')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
