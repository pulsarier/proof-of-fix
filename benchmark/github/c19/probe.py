from attrs import define, field

def observed(explicit):
    seen = []
    def transform(cls, attributes):
        seen.extend(item.alias for item in attributes)
        return attributes
    @define(field_transformer=transform)
    class C:
        _value: int = field(default=0, alias='value') if explicit else field(default=0)
    return seen == ['value']

def actual():
    return observed(False)

def control():
    return observed(True)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
