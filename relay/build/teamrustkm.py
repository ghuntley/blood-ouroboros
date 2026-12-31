def nil(s):
    assert s.endswith('\n')
    assert ',' not in s and '/*' not in s and '*/' not in s
    return '/*\n' + ''.join(';{output} ,'+line+',\n' for line in s[:-1].split('\n')[::-1]) + '*/\n'
wrap={'nil':nil}
labels={'nil':['NIL','achester88/nil']}
def register(reg):
    reg('nil','teamrustkm',[],[
        ('/*\n;{output} res\n;6 * 7 = res\n*/\n','42\n'),
        ('/*\n;{output} ,second,\n;{output} ,first,\n*/\n','first\nsecond\n'),
        (nil('a"b\nc\\d\n'),'a"b\nc\\d\n')
    ],'github.com/achester88/nil')
