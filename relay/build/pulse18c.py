def emit(s):
    depth=0
    for c in s:
        if c=='[':depth+=1
        elif c==']':depth-=1
        assert depth>=0
    assert not depth
    return '['+s+']d\n'
wrap={'ende':emit}
labels={'ende':['Ende','Ende object queues, fields and primitive methods / CPython WASI']}
def register(reg):
    reg('ende','python',['-B','/tools/pulse18c/run.py'],[
        ('[hello ][there]<>[.]<:&d','hello there'),
        ('[a][b]<ddd','aba'),
        ('[name][Jay]=[name]?d','Jay'),
        ('[obj]{[x][London]=[show][[x]?d]=}=[obj]?[(show)]:','London'),
        ('#[42]<:d','42'),
        (emit('Left [nested] right\n'),'Left [nested] right\n')],'esolangs.org/w/index.php?title=Ende&oldid=54295')
