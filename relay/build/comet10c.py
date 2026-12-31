def program(body):return 'Some,\n'+body+'\nNone,'
def encode(s):
    assert '\n' not in s and '\r' not in s
    return program('Yes '+s)
wrap={'nonecomma':encode}
labels={'nonecomma':['None,','Independent conditional and loop subset / CPython WASI']}
negative='Some,\nMaybe? x==0\nNone,'
def register(reg):
    reg('nonecomma','python',['-B','/tools/comet10c/main.py'],[
        (encode('Hello, world!'),'Hello, world!'),
        (program('Say. i 7\nMaybe? i==7\nPossibly? Yes Yes!\nSure\nMaybe? i==1\nPossibly? Yes No!\nSure'),'Yes!'),
        (program('Say. i 3\nSo?\nYeah i\nUhh i - 1\ni==0 Oh'),'321'),
        (program('Say. a 6\nUhh a * 7\nYeah a'),'42')
    ],'esolangs.org/w/index.php?title=None%2C&oldid=144842')
