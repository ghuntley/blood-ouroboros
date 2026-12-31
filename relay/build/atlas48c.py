def encode(s):
    assert s.isascii()
    # Initialize the register to e. Unescaped e in runtime hexadecimal
    # table data then produces e without any table transformation.
    return 'e"qe""'+s.translate(str.maketrans({'q':'qq','"':'q"','\n':'qn'})) + '"\n'
wrap={'quotelang48':encode}
labels={'quotelang48':['"quote','"quote string and repeat subset / CPython WASI']}
def register(reg):
    reg('quotelang48','python',['-B','/tools/atlas48c/quote.py'],[
        ('e"qe""He"e"l"uo"o, Wor"o"d!"','Hello, World!'),
        ('e"ab"u"<e>"o','<ab><ab>ab'),
        ('e"x"e"e+e"uo"qn"','x+xx+x\n')],
        'esolangs.org/wiki/%22quote')
