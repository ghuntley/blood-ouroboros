import re
def mircscript(s):
 assert s.endswith('\n') and s.isascii()
 terms=re.findall(r'[a-zA-Z0-9_.]+|[^a-zA-Z0-9_.]',s[:-1])
 return 'alias main { echo -a $+('+','.join(x if re.fullmatch(r'[a-zA-Z0-9_.]+',x) else '$chr('+str(ord(x))+')' for x in terms)+') }\n'
wrap={'mircscript':mircscript}
labels={'mircscript':['mIRC Script','Original offline alias interpreter on CPython WASI']}
controls=[('alias times { var %r = $1 * $2 | return %r }\nalias main { echo -a $times(6,7) }\n','42\n'),('alias main { var %x = ABCdef | echo -a $+($lower($left(%x,3)),$chr(33),$len(%x)) }\n','abc!6\n'),(mircscript('X "y" $$%\n'),'X "y" $$%\n')]
negative='alias main { echo -a $chr(65 }\n'
def register(reg):
 reg('mircscript','python',['-B','/tools/nova52a/run.py'],controls,'www.mirc.com/help/html/aliases.html')
