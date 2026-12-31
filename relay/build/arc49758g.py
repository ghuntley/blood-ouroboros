def encode(s):
 assert not any(c in s for c in ':;\n\r')
 return 'j:'+s+';p:j'
labels={'acsemi':['A:;','Variable slots, floating arithmetic and jumps / CPython WASI']}
wrap={'acsemi':encode}
controls=[('j:3.0;l:4.0;m:j:l;p:j','12.0'),('j:hi;p:j','hi'),('b:8.0;c:4.0;d:b:c;p:b','2.0'),('b:10.0;c:3.0;s:b:c;p:b','7.0')]
negative='p:j'
def register(reg):
 reg('acsemi','python',['-B','/tools/arc49758g/main.py'],controls,'esolangs.org/w/index.php?title=A%3A%3B&oldid=109710')
