from semver import Version

def parts(stop):
    version = Version.parse('1.2.3')
    try:
        return version[0:stop]
    except Exception as exc:
        return type(exc).__name__

def actual():
    return parts(4)

def control():
    return parts(3)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
