def emit(s):
 assert s.isascii() and not any(t in s for t in ('\n','\r','{input}'))
 return '3\nA>\nB|'+s+'\nC!\nA0B0C0\n'
wrap={'platts':emit}
labels={'platts':['Platts','Independent two-tag interpreter / QuickJS']}
def register(reg):
 reg('platts','qjs',['--std','--script','/tools/nova06a.js'],[
 ('4\nA>\nB|Hello World!\nH>K\nK!\nA0B0','Hello World!'),
 ('4\nA>Q0B0C0\nQ|X\nB|y\nC!\nA0','Xy'),
 ('3\naa>\nbb|hi\ncc!\naa00bb00cc00','hi'),
 ('3\nA>\nB|X\nC!\nA0B0A0B0C0','X'),
 ('3\nA>\nB|a{input}b\nC!\nA0Z0B0C0','ab')
 ],'esolangs.org/w/index.php?title=Platts&oldid=50832')
bad=[b'2\nA>\nBB|x\n',b'1\nA |bad']
