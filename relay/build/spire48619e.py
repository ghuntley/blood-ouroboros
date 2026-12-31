def encode(s):
 assert s.isascii() and s.endswith('\n') and '\n' not in s[:-1]
 return "C'"+s[:-1].replace("'","'\n'"+"+"*39+">'\nC'")+"'\nADDRESS 0\n'[.>]'\nLI 1,10\nPUT 1\n"
wrap={'frak19':encode}
labels={'frak19':['FRAK','FRAK/ASA register, memory and instruction literal subset / QuickJS']}
controls=[("LI 2,3\nLI 1,65\nDO 2\nPUT 1\nINC 1\nDEC 2\nOD 2","ABC"),("LI 1,42\nLI 2,24\nA 1,2\nPUT 1","B"),("C'abc'\nADDRESS 1\n'+.>.'","cc"),(encode('abc\n'),'abc\n')]
reject='DO 1\nPUT 1'
def register(reg):reg('frak19','qjs',['--std','--script','/tools/spire48619e/f.js'],controls,'esolangs.org/wiki/FRAK')
