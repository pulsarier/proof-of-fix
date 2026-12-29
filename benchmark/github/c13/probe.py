from humanize import filesize

def actual():
    return filesize.naturalsize(10**24) == '1.0 YB'

def control():
    return filesize.naturalsize(10**23) == '100.0 ZB'

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
