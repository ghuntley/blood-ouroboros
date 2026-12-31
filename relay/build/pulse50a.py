def encode(s):
 assert s.isascii() and '\0' not in s
 # Emit static bytes as integer constants so quotes do not proliferate.
 chunks=s.split('__INSERT_TABLE__')
 code=[' '.join(str(ord(c)) for c in reversed(chunk)) for chunk in reversed(chunks)]
 return '0 '+' "__INSERT_TABLE__" '.join(code)+' (>)w\n'
wrap={'clem':encode}
labels={'clem':['Clem','First-class compound functions and stack interpreter / CPython WASI']}
negative='1 2 ( -'
tests=[('0 10 "Hi!"(>)w','Hi!\n'),('5 3 (-)($+$).w%c','8'),('65 # + > >','BA'),(encode('z"aaa"bb\n'),'z"aaa"bb\n')]
def register(reg):
 reg('clem','python',['-B','/tools/pulse50a/clem.py'],tests,'esolangs.org/w/index.php?title=Clem&oldid=190966')
