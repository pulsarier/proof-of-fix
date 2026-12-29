import click

def optional(invoke):
    group = click.Group('main', invoke_without_command=invoke)
    ctx = click.Context(group, info_name='app.py')
    return '[COMMAND]' in group.get_usage(ctx)

def actual():
    return optional(True)

def control():
    return optional(False)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
