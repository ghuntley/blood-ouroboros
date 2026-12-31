import re
def encode(s):
 parts=[]
 for part in re.split('(["\r\n])',s):
  if part in ('"','\r','\n'):parts.extend(['cac','add '+str(ord(part)),'das'])
  elif part:parts.append('dst "'+part+'"')
 return '\n'.join(parts)+'\nbrk\n'
wrap={'assemble':encode}
labels={'assemble':['Assemble','Independent accumulator and register interpreter / CPython WASI']}
t='abc\\d"ef\n  hi\n'
controls=[('mov ax, 7\nmov bx, 6\nmov cx, ax * bx\ndvr cx\nbrk','42'),('add 65\n%again%\ndas\nadd 1\njls 68 ~again\nbrk','ABC'),('add 14\nmod 2\njze ~yes\ndst "odd"\nbrk\n%yes%\ndst "even"\nbrk','even'),(encode(t),t)]
negative='add 3\ninvalid op\n'
def register(reg):
 reg('assemble','python',['-B','/tools/comet54c/assemble.py'],controls,'esolangs.org/w/index.php?title=Assemble&oldid=145168')
