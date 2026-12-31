"""Preserve Nybl literal braces across string interpolation."""
from json import dumps
def emit(s):
    assert s.endswith('\n')
    return 'print('+dumps(s[:-1]).replace('{',r'\{')+')\n'
wrap={}
labels={}
def register(reg):
    pass
