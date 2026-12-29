import attr
import attrs

def metadata_exports_resolve(module):
    names = {'__author__', '__copyright__', '__description__', '__email__', '__license__', '__title__', '__url__'}
    return all(hasattr(module, name) for name in names.intersection(module.__all__))

def actual():
    return metadata_exports_resolve(attrs)

def control():
    return metadata_exports_resolve(attr) and hasattr(attr, 's')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
