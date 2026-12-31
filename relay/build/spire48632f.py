import re
def encode(s):
 assert '\r' not in s
 out=[]
 for line in s.split('\n'):
  for chunk in re.split('(['+chr(34)+chr(39)+'#$]|'+re.escape(chr(92))+'+)',line):
   if not chunk:continue
   if chunk[0] in (chr(34),chr(39),'#','$',chr(92)):
    e='CHAR('+str(ord(chunk[0]))+')'
    if len(chunk)>1:e='STR('+e+','+str(len(chunk))+')'
   else:e="'"+chunk+"'"
   out.append('PRINT '+e+':')
  out.append('PRINT CHAR(10):')
 return '\n'.join(out[:-1])+'\nEND\n'
wrap={'jbc32':encode}
labels={'jbc32':['jBC','jBASE scalar variables, PRINT and ascending loops / CPython WASI']}
controls=[('PRINT STR(CHAR(65),3):','AAA'),('FOR K=1 TO 3\nPRINT K*K:\nNEXT K\nEND','149'),('N=6\nPRINT N*7, N+3','42\t9\n'),('X="yes"\nPRINT X:X','yesyes\n'),(encode('ok\nyes'),'ok\nyes')]
bad=['PRINT missing','NEXT J']
def register(reg):reg('jbc32','python',['-B','/tools/spire48632f/main.py'],controls,'jbc-lang.org/pages/print.html')
