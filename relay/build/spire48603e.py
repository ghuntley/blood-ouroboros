def encode(s):
    assert '/' not in s
    return '1*/'+s+'/\n'
wrap={'bitter03':encode}
labels={'bitter03':['Bit-ter lang','Independent Bit-ter slot and logical interpreter / CPython WASI']}
def register(reg):
 reg('bitter03','python',['-B','/tools/spire48603e/main.py'],[
 ('/1/1- /0/2- |-1-&-2- |(¬(-1-&-2-))&(¬(¬(-1-)&¬(-2-)))','01'),
 ('/1/3- -3- |¬-3-','10'),
 ('1*/Hello World!/','Hello World!'),
 ('|(1&1)&¬0 |0&1','10')],'esolangs.org/w/index.php?title=Bit-ter_lang&oldid=177676')
