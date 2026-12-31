import re
def sensetalk(s):
 assert s.endswith('\n') and s.isascii()
 parts=re.findall(r'[^"\x00-\x1f]+|.', s[:-1], re.S)
 return 'put '+' & '.join('"'+a+'"' if len(a)>1 or a.isprintable() and a!='"' else 'NumToChar('+str(ord(a))+')' for a in parts)+'\n'
def cowgol(s):
 assert s.isascii()
 return 'include "cowgol.coh"; '+''.join('print("'+v+'"); ' if v[0] not in '"\\\n\r\t' else 'print_char('+str(ord(v))+'); ' for v in re.findall(r'[^"\\\n\r\t]+|.',s,re.S))+'\n'
wrap={'sensetalk':sensetalk,'cowgol':cowgol}
labels={'sensetalk':['SenseTalk','SenseTalk put and numeric expression subset / CPython WASI'],'cowgol':['Cowgol','Cowgol uint8 and standard output subset / CPython WASI']}
controls={
 'sensetalk':[('put 6 into x\nput "Product: " & x multiplied by 7\n','Product: 42\n'),('put CharToNum("D") minus 3 into n\nput NumToChar(n) & NumToChar(n plus 1)\n','AB\n')],
 'cowgol':[('include "cowgol.coh"; var i: uint8 := 64; i := i + 1; print_char(i); print_char(i + 1); print_nl();','AB\n'),('include "cowgol.coh"; print("Value ");print_char(7 * 7);print_nl();','Value 1\n')]}
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/atlas42a/'+n+'.py'],controls[n],'rosettacode.org/wiki/Category:'+labels[n][0])
