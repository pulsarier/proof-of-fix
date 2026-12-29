import pluggy

spec = pluggy.HookspecMarker('probe')
impl = pluggy.HookimplMarker('probe')

class Specs:
    @spec
    def a_hook(self, value):
        pass

    @spec
    def b_hook(self, value):
        pass

class Good:
    @impl
    def a_hook(self, value):
        return value

class Bad(Good):
    @impl
    def b_hook(self, unexpected):
        return unexpected

def manager():
    pm = pluggy.PluginManager('probe')
    pm.add_hookspecs(Specs)
    return pm

def actual():
    pm = manager()
    try:
        pm.register(Bad(), name='p')
    except pluggy.PluginValidationError:
        return pm.get_plugin('p') is None and not pm.hook.a_hook.get_hookimpls()
    return False

def control():
    pm = manager()
    plugin = Good()
    pm.register(plugin, name='p')
    return pm.get_plugin('p') is plugin and pm.hook.a_hook(value=7) == [7]

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
