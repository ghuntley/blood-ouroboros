def kamby(s):
    assert s.endswith('\n') and "'" not in s and chr(92) not in s
    return "print('"+s[:-1]+"')\n"
wrap={'kamby':kamby}
labels={'kamby':['Kamby','henriquegogo/kamby 0.2.0']}
def register(reg):
    reg('kamby','lanekamby',[],[('print(6 * 7)\n','42\n'),('x := 8; print(x + 3)\n','11\n'),("print('two' ' words')\n",'two words\n')],'github.com/henriquegogo/kamby/tree/b5142a91be5d2c8b776b3dd79e3383c193213628')
