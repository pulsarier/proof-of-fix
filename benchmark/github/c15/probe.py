import markdown

def actual():
    return markdown.markdown('**term(test)**suffix') == '<p><strong>term(test)</strong>suffix</p>'

def control():
    return markdown.markdown('**term(test)** suffix') == '<p><strong>term(test)</strong> suffix</p>'

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
