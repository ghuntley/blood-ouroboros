import json
def andchain(s):
    return 'print '+json.dumps(s,ensure_ascii=False)+' && exit'
wrap={'andchain':andchain}
labels={'andchain':['And','Rdococ, lazy expression interpreter / CPython WASI']}
def register(reg):
    reg('andchain','python',['-B','/tools/orbit16b/andlang.py'],[
        ('false && print "no" || print "ok" && exit','ok'),
        ('x := x + 1 && print x && x = 3 && exit','123'),
        ('x[2] := 7 && print x[2] * 6 && exit','42'),
        ('(true || 1 / 0) && exit',''),
        (andchain('abc"\\xyz\n'),'abc"\\xyz\n')
    ],'esolangs.org/w/index.php?title=And&oldid=143954')
