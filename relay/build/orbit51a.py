def six6(s):
    assert s.endswith('\n') and all(x.strip(' ')==x and not x.startswith('var') for x in s[:-1].split('\n'))
    return ''.join('varA='+x+'\nprintvarA\n' for x in s[:-1].split('\n'))+'end\n'
wrap={'six6':six6}
labels={'six6':['6ix','Ouroboros 6ix subset / CPython WASI']}
controls=[('varA=4\ngotovarA\nprint skip\nloop\nprint hello\nloop\nend','hello\nhello\n'),('varA=x=y\nvarB=varA\nvarA=z\nprintvarB\nend\nprint no','x=y\n')]
def register(reg):
    reg('six6','python',['-B','/tools/orbit51a/main.py'],controls,'esolangs.org/wiki/6ix')
