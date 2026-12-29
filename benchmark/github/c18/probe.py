import yaml

def handled(source):
    try:
        list(yaml.safe_load_all(source))
    except yaml.YAMLError:
        return True
    except Exception as exc:
        return type(exc).__name__
    return True

def actual():
    return handled('._\n')

def control():
    return handled('.5\n')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
