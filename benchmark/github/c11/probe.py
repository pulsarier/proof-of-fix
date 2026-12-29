import pluggy
from types import SimpleNamespace
from unittest.mock import patch

def loaded_manager():
    pm = pluggy.PluginManager('probe')
    plugin = SimpleNamespace()
    entry = SimpleNamespace(group='probe', name='p', load=lambda: plugin)
    dist = SimpleNamespace(entry_points=[entry], metadata={'Name': 'demo'}, version='1.0')
    with patch('pluggy._manager.importlib.metadata.distributions', return_value=[dist]):
        pm.load_setuptools_entrypoints('probe')
    return pm, plugin

def actual():
    pm, plugin = loaded_manager()
    pm.unregister(plugin)
    return len(pm.list_plugin_distinfo())

def control():
    pm, plugin = loaded_manager()
    return len(pm.list_plugin_distinfo())

import json
def capture(f):
    try:
        return repr(f())
    except Exception as error:
        return type(error).__name__
print(json.dumps(dict(actual=capture(actual),control=capture(control))))
