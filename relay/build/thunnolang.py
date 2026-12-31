import json
def quote(s):
    assert s.endswith('\n') and not s[:-1].endswith('\\')
    return json.dumps(s[:-1])+'\n'
wrap={'thunno2':quote}
labels={'thunno2':['Thunno 2','thunno2 2.2.33 / CPython']}
def register(reg):
    reg('thunno2','python',['-B','/tools/thunno/main.py'],[('6 7×','42\n'),('10 3+','13\n')],'github.com/Thunno/Thunno2')
