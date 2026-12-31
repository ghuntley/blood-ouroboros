def enc(s):
 assert s.startswith('=== -') and set(s).issubset(set(map(chr,range(32,127)))|{'\n'})
 return '\x1b@\x1bD\x04\x00===\t'+s[4:]
wrap={'escp19':enc}
labels={'escp19':['ESC/P','Epson printer cursor, width and tab control / CPython WASI']}
controls=[('ab\bc\n','ac\n'),('\x1bD\x03\x00a\tb\n','a  b\n'),('\x1bW1xy\x1bW0z','x y z'),('a\x1b$\x18\x00b','a   b')]
reject='\x1bW9'
def register(reg):reg('escp19','python',['-B','/tools/spr52019d/main.py'],controls,'files.support.epson.com/pdf/general/escp2ref.pdf')
