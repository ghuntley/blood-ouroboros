def domain15(s):
    assert '"' not in s
    return '1/x="'+s+'"\n1/x~msg\nmsg>2\n_\n"msg\n'
wrap={'domain15':domain15}
labels={'domain15':['Domain','History, movement and merging / CPython WASI']}
def register(reg):
    reg('domain15','python',['-B','/tools/orbit15b/main.py'],[
       ('1/x=40\n2/x=2\n2/x>1\n1/2/x-2/0\n"1/x','42'),
       ('1/x="hi"\n1/x~str\nstr>2\nstr-1/1\n"str/d\n"2/x','2hi'),
       ('3/x=50\n3/x>0\n0/x=0/x-8\n"0/x','42'),
       ('1/x="a"\n2/x="b"\n2/x>1\n1/2/x-2/1\n"1/x','ab'),
       (domain15('hello\nworld\n'),'hello\nworld\n')
    ],'esolangs.org/w/index.php?title=Domain&oldid=131278')
