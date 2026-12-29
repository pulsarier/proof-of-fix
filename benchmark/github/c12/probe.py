from io import BytesIO
from babel.messages.extract import extract_python

def finds_key(source):
    records = extract_python(BytesIO(source.encode('utf-8')), ['pgettext'], [], {})
    for _, _, messages, _ in records:
        if isinstance(messages, (tuple, list)):
            if 'key' in messages:
                return True
        elif messages == 'key':
            return True
    return False

def actual():
    return finds_key('pgettext(context, dictionary["key"])')

def control():
    return finds_key('pgettext(context, "key")')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
