def emit(s):
    depth=0
    for c in s:
        if c=='[':depth+=1
        elif c==']':depth-=1
        assert depth>=0
    assert not depth
    return '['+s+']d\n'
wrap={'forobj':emit}
labels={'forobj':['Forobj','Forobj interpreted command queues and scoped stacks / CPython WASI']}
def register(reg):
    reg('forobj','python',['-B','/tools/pulse18b/run.py'],[
        ("'6'7*d",'42'),
        ("[>x $x $x *]>square '9 $square.1d",'81'),
        ("[\"hit\"d][\"miss\"d]'5'4=?",'miss'),
        ("'3>n [,$n d $n '1- , >n !; \\],._%",'321'),
        ("[\"!\"d]#z_ \"Hi\"d z",'Hi!'),
        (emit('ok \\\n"true"'),'ok \\\n"true"')],'esolangs.org/w/index.php?title=Forobj&oldid=53785')
