from werkzeug.routing import Map, Rule

def resolves(value):
    adapter = Map([Rule('/<float:x>', endpoint='foo')]).bind('bar')
    url = adapter.build('foo', values={'x': value})
    return adapter.test(url)

def actual():
    return resolves(0.00001)

def control():
    return resolves(1.0)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
