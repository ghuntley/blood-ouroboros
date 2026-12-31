def emit(s):
    s=s.removesuffix("\n")
    assert '\n' not in s
    return '⒉R\n'+s+'\n'
wrap={'policy17':emit}
labels={'policy17':['Policy Policy','Relative policy references, invalidation, repeat and read / CPython WASI']}
controls=[(emit('hello'),'hello\n'),('↓R\n⒊R\nhi\nbye','hi\nbye\n'),('⒊R;↓R\n⒊X\nno\nyes','yes\n'),('⒋R\n⒋R\nR\nlast','last\n'),('⒌R\nwrapped\n⒊X','wrapped\n')]
bad=['①X','⒉F∞;R\n?','R;bad\nhi']
def register(reg):
    reg('policy17','python',['-B','/tools/arc49717b/main.py'],controls,'esolangs.org/w/index.php?title=Policy_Policy&oldid=66205')
