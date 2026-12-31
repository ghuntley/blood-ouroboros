def holypy(s):
    assert "'''" not in s and '\r' not in s and not s.endswith(('\\',"'"))
    assert 'ZzB' not in s and 'ZzQ' not in s
    t=s.replace('\\','ZzB').replace('"','ZzQ')
    return "'%s', r'''"+t+"'''.replace('ZzB',chr(92)).replace('ZzQ',chr(34))\n"
wrap={'holypy':holypy}
labels={'holypy':['HolyPy','Original AST interpreter for formatted output and control flow / CPython WASI']}
negative={'holypy':('if True:\n "a"\nelse:\n "b"','invalid statement')}
def register(reg):
    reg('holypy','python',['-B','/tools/comet08a/main.py'],[
       ('x=6*7\n"%s %d", [x, 2], x','[42, 2] 42'),
       ('a=3\nwhile a>0:\n "%d",a\n a-=1\nreturn\n"end"','321'),
       ('if 3>1:\n "hello\\n"','hello\n'),
       (holypy('say "hi"\n100%\\abc\n'),'say "hi"\n100%\\abc\n'),
    ],'esolangs.org/w/index.php?title=HolyPy&oldid=118215')
