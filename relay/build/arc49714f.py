D='__INSERT_TABLE__'
def emit(s):
 return '; out '+D.join(x.encode('ascii').hex() for x in s.split(D))+' ;\n'
controls=[('ff 4141\n$ 41\n41 42\n; out $ ;','BB'),('ff 4a4b4c\n; out (0x02-0x05) ;','KL'),('; goto @done ;\n; out 30 ;\n[ done ]\n; out 31 ;','1')]
negative='ff hi'
labels={'aris14':['Arís','Independent subset interpreter / CPython WASI']}
wrap={'aris14':emit}
def register(reg):reg('aris14','python',['-B','/tools/arc49714f/main.py'],controls,'esolangs.org/w/index.php?title=Ar%C3%ADs&oldid=139858')
