def sash13(s):
    assert s.endswith('\n') and chr(34) not in s and len(s.split())==1 and s.strip()==s[:-1]
    return s[:-1]+' print\n'
wrap={'sash13':sash13}
labels={'sash13':['SaSH','Ezya* stack language / CPython WASI']}
negative=('1 +','stack underflow')
def register(reg):
 reg('sash13','python',['-B','/tools/comet13c/sash.py'],[
 ('i 0 = loop i print i i 1 + = i 3 < endloop','0\n1\n2\n'),
 ('10 20 30 0 select print','10\n'),
 ('5 2 == if "No" print else "Yes indeed" print endif','Yes indeed\n'),
 ('3 10 < 5 2 != and if 9 6 * print endif','54\n'),
 ],'esolangs.org/w/index.php?title=SaSH&oldid=206783')
