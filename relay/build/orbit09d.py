def lananang(s):
 assert s.isascii()
 return '=[output{s<'+s.replace('~','~~').replace('>','~>').replace('?','~?')+'>}]\n'
wrap={'lananang':lananang}
labels={'lananang':['Lananang','Lananang tagged scalar and list subset / CPython WASI']}
tests=[('![x:i<6>] =[output{=[x]*i<7>}]\n','42'),('![a:l<s<left>,s<right>>] =[output{=[a[i<1>]]}]\n','right'),('![k:i<9223372036854775807>+i<1>] =[output{s.<=[k]>}]\n','-9223372036854775808'),('![v:l<i<1>,i<2>,i<3>>] =[output{=[length{=[v]}]}]\n','3'),(lananang('> hello ? ~~\n'),' > hello ? ~~\n'.lstrip())]
def register(reg):
 reg('lananang','python',['-B','/tools/orbit09d/lananang.py'],tests,'esolangs.org/wiki/Lananang')
