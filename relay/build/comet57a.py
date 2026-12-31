def emit(s):
    assert s.isascii() and '\n' not in s and '\r' not in s and s not in ('OUT','IN','out')
    return 'next='+s+'\nnext=OUT'
wrap={'stupid':emit}
labels={'stupid':['Stupid','Stupid assignment and while interpreter / CPython WASI']}
negative='missing=OUT'
def register(reg):
    reg('stupid','python',['-B','/tools/comet57a.py'],[
       ('v=1\nx=v==1.\n    v=OUT\n    v=0\nv=OUT','10'),
       ('a=red\nA=green\nA=OUT\na=OUT','greenred'),
       ('x=before\nx=after\nx=out','after')],'esolangs.org/w/index.php?title=Stupid&oldid=72894')
