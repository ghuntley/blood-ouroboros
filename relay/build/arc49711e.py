import json
def source(s):
    return 'Bob is a zombie\nsummon\ntask Speak\nsay '+json.dumps(s)+'\nanimate\nanimate'
wrap={'zombie11':source}
labels={'zombie11':['ZOMBIE','Single zombie entity with task memory and stack arithmetic / Python WASI']}
reject=('x', 'invalid entity')
def register(reg):
    reg('zombie11','python',['-B','/tools/arc49711e/main.py'],[('Bob is a zombie\nsummon\ntask Speak\nremember 2 3\nsay moan Bob\nanimate\nanimate', '5'), ('Bob is a zombie\nsummon\ntask Speak\nsay turn 4\nanimate\nanimate', '-4'), ('Bob is a zombie\nsummon\ntask Speak\nremember 6\nremember moan Bob 5\nsay moan Bob\nanimate\nanimate', '11')],'esolangs.org/w/index.php?title=ZOMBIE&oldid=68741')
