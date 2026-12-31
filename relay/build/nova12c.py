def cf0x10(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 parts=s[:-1].split(chr(39))
 return (' '+chr(34)+chr(39)+chr(34)+' ').join(chr(39)+p+chr(39) for p in parts)+'\n'
wrap={'cf0x10':cf0x10}
labels={'cf0x10':['Comefrom0x10','Unqualified conditional dispatch / CPython WASI']}
def register(reg):
 reg('cf0x10','python',['-B','/tools/nova12c/main.py'],[
 ('n = 3\ncomefrom if n\nn\nn = n - 1\n"done"','3\n2\n1\ndone\n'),
 ('name = "Ada"\n"Hello " name\n2 + 5 * 8','Hello Ada\n42\n'),
 ('n = 7\ncomefrom if n is 7\nn * 6','42\n'),
 ('x = 1\ncomefrom if x\n"unreachable"\ncomefrom if x\n"last"','last\n'),
 ('missing\n"one" + "two"\n"valid"','valid\n'),
 (cf0x10('17 + 3\n'),'17 + 3\n')
 ],'esolangs.org/w/index.php?title=Comefrom0x10&oldid=78136')
