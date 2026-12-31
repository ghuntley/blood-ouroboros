def emit(s):
    assert s.isascii() and '"' not in s
    return '[0;"'+s+'";5]\n'
wrap={'slistp':emit}
labels={'slistp':['Slistp','Slistp list-function subset with ASCII return value / CPython WASI']}
def register(reg):
    reg('slistp','python',['-B','/tools/orbit01b.py'],[
      ('[0;[30;[10;25]];5;1;4]','A'),
      ('[0;[7;10];5;2;4]','F'),
      ('[0;"BCD";-1;5]','ABC'),
      ('[0;[65;66];5;3;4]','A')],'esolangs.org/wiki/Slistp')
