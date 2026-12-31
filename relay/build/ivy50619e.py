import re
def enc(s):
 assert s.isascii() and '\r' not in s
 return '10 PRINT '+' '.join("'" if p=='\n' else '$34' if p=='"' else '"'+p+'"' for p in re.split('(["\n])',s) if p)+'\n20 END\n'
wrap={'atomac19':enc}
labels={'atomac19':['Acorn Atom','Atom BASIC integer, label and PRINT subset / CPython WASI']}
controls=[('10 A=65\n20 DO\n30 PRINT $A\n40 A=A+1\n50 UNTIL A>67','ABC'),('10 GOSUB x\n20 END\n30x PRINT $#41\n40 RETURN','A'),('10 @=0\n20 B=6*7\n30 PRINT B \'','42\n'),(enc('a"b\n'),'a"b\n')]
reject='10 DO'
def register(reg):reg('atomac19','python',['-B','/tools/ivy50619e/main.py'],controls,'en.wikipedia.org/w/index.php?title=Acorn_System_BASIC&oldid=1366938684')
