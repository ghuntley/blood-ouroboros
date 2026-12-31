def oida(s):
 assert s.endswith('\n')
 assert '\n' not in s[:-1]
 return 'druck('+(' + '+chr(39)+'"'+chr(39)+' + ').join(chr(34)+p+chr(34) for p in s[:-1].split(chr(34)))+')\n' 
wrap={'oida':oida}
labels={'oida':['OidaScript','ckist2/oidascript']}
def register(reg):
 reg('oida','python',['-B','/tools/teamesozq/main.py'],[('druck(6 * 7)','42\n'),("druck('abc')",'abc\n'),(oida('abc"test\n'),'abc"test\n')],'github.com/ckist2/oidascript/tree/18d555552fb675e925c90619a68a16dbe564f538')
