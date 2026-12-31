def num1231(s):
    assert '\n' not in s and '\r' not in s
    return '0 1 2 '+s
wrap={'num1231':num1231}
labels={'num1231':['1231','Earthrulerr / CPython WASI']}
def register(reg):
    reg('num1231','python',['-B','/tools/atlas17b/main.py'],[
        ('0 8 1 Hello, 0 8 2 World! 0 9 1 0 10 0 9 2','Hello,\nWorld!'),
        ('0 1 1 A 0 20 0 1 1 cool 0 20 0 1 1 number 0 20 0 1 1 is 0 20 0 4 5 3','A cool number is 15'),
        ('0 6 2 4 0 20 0 -2 8 10 0 10 0 -4 12 3','16 -2\n4'),
        (num1231('Hello, World!'),'Hello, World!')
    ],'esolangs.org/w/index.php?title=1231&oldid=109709')
