import h11

def accepts(count):
    headers = [(b'Host', b'example.org')] + [(b'Content-Length', b'42')] * count
    try:
        request = h11.Request(method=b'POST', target=b'/', headers=headers)
    except Exception as exc:
        return type(exc).__name__
    return (b'content-length', b'42') in request.headers

def actual():
    return accepts(2)

def control():
    return accepts(1)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
