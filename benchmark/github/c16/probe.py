import markdown
import re

def retains_e(source):
    html = markdown.markdown(source)
    return 'e' in re.sub(r'<[^>]+>', '', html)

def actual():
    return retains_e('***l* * **e**')

def control():
    return retains_e('*l* * **e**')

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
