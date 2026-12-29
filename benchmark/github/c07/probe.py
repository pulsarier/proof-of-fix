from werkzeug.datastructures import MIMEAccept

def actual():
    return MIMEAccept([('application/xml', 1.0)]).accept_html

def control():
    return MIMEAccept([('text/html', 1.0)]).accept_html

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
