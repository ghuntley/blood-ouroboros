import json
D='__INSERT_TABLE__'
def emit(s):
 return D.join(''.join('00 %02x\n'%ord(c) for c in t) for t in s.split(D))+'01 00\n'
wrap={'simple48':emit}
labels={'simple48':['SimpIe progranning language','Hexadecimal stack, arithmetic, permutation and output subset / qjs']}
def register(reg):
 reg('simple48','qjs',['--std', '--script', '/tools/spr52048e.js'],controls,'esolangs.org/w/index.php?title=SimpIe_progranning_language&oldid=79084')
controls=[('00 40\n00 01\n07 00\n01 00\n', 'A'), ('00 42\n00 41\n06 00\n01 00\n', 'AB'), ('00 45\n09 00\n00 02\n08 00\n01 00\n', 'EC')]
negative='04 00\n01 00\n'
