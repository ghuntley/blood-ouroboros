import re
def emit(s):
    assert s.isascii()
    parts=[]
    for p in re.split('(["\n])',s):
        if p:parts.append((str(ord(p))+';CHR' if p in ['"','\n'] else '"'+p+'"')+';WRITE')
    return '('+';'.join(parts)+')\n'
wrap={'gasoil':emit}
labels={'gasoil':['GASOIL','Independent postfix program and data stacks / CPython WASI']}
controls=[('(6;7;*;0;STO;0;RCL;WRITE)','42'),('(2;3;<;("yes";WRITE);("no";WRITE);ITE)','yes'),('(5;(DUP;*);PARSE;WRITE)','25'),(emit('a";b\\c\n'),'a";b\\c\n')]
def register(reg):reg('gasoil','python',['-B','/tools/spire48601a.py'],controls,'esolangs.org/w/index.php?oldid=33296')
