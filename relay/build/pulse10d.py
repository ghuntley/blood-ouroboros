def encode(s):
    assert s.endswith('\n') and "'" not in s and '\n' not in s[:-1]
    return "write('"+s[:-1]+"')\n"
wrap={'interpriterlol':encode}
labels={'interpriterlol':['Interpriterlol','Independent Interpriterlol 1.0 references and jumps / CPython WASI']}
negative='a = 3\na ~= 4'
def register(reg):
    reg('interpriterlol','python',['-B','/tools/pulse10d/main.py'],[
        ('a = 3\nb = ~a\nb = 42\nb ~= 5\nwrite(a)\nwrite(b)','42\n5\n'),
        ('goto(2)\nwrite("bad")\nwrite("ok")','ok\n'),
        ('a = [3, 7]\nwrite(a[1]*6)\nwrite(7 =< 3)','42\n0\n'),
        (encode('hello "world"\n'),'hello "world"\n')
    ],'esolangs.org/w/index.php?title=Interpriterlol&oldid=195985')
