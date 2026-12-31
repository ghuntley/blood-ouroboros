import re
def s2(s):
 assert '\0' not in s
 return ''.join(str(ord(x))+',' if i%2 else '16777216#|'+x+'|\\xO' for i,x in enumerate(re.split(r'(["|\x01-\x1f])',s)) if x)+'\n'
def nord(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'nord':nord,'s2':s2}
labels={'nord':['Nord','dburkart/nord'],'s2':['S2','CCurl/S2']}
def register(reg):
 reg('nord','cmoraanord',[],[('print(6*7)\n','42\n'),('print(5+3)\n','8\n'),(nord("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/dburkart/nord')
 reg('s2','cmoraas2',[],[('6 7 *.\n','42'),('5 # +.\n','10'),(s2('a"|b\nc\\d\n'),'a"|b\nc\\d\n')],'github.com/CCurl/S2')
