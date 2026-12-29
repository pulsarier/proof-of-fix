import click
import inspect

def bracketed(required):
    choice = click.Choice(['red', 'blue'])
    param = click.Argument(['color'], type=choice, required=required)
    ctx = click.Context(click.Command('paint'))
    if 'ctx' in inspect.signature(choice.get_metavar).parameters:
        value = choice.get_metavar(param=param, ctx=ctx)
    else:
        value = choice.get_metavar(param)
    return value.startswith('[') and value.endswith(']')

def actual():
    return bracketed(True)

def control():
    return bracketed(False)

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
