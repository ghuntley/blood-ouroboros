D='__INSERT_TABLE__'
def golfa08(s):
    assert s.isascii() and '\n' not in s
    return D.join(t[::-1] for t in reversed(s.split(D)))+'Ｍ'
wrap={'golfa08':golfa08}
labels={'golfa08':['Golf (A)','Single-turtle horizontal canvas subset / CPython WASI']}
negative={'golfa08':('＋','empty stack')}
def register(reg):
    reg('golfa08','python',['-B','/tools/arc49708c/main.py'],[
      ('Hello, World!Ｍ','!dlroW ,olleH'),
      ('hiＰ','hih'),
      ('abＭcdＰ','bacdcab'),
      ('abcＭＭ','abc')
    ],'esolangs.org/w/index.php?title=Golf_(A)&oldid=191842')
