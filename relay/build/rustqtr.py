def rasm(s):
 assert s.endswith('\n') and ';' not in s and s[-2].strip()
 return 'out '+s[:-1]+';HALT\n'
wrap={'rasm':rasm}
labels={'rasm':['RASM','rasm-lang 1.2.0']}
def register(reg):
 reg('rasm','rustqtr',[],[('int a 35;inc a 7;outv a;HALT','42\n'),('str msg Hello World;outv msg;HALT','Hello World\n'),('out Hi;HALT','Hi\n')],'github.com/Thepuppetqueen57/rasm')
