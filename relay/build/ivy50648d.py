import json
D='__INSERT_TABLE__'
def emit(s):
 assert '\n' not in s
 return '.strings en_US\nLet 1 be translated to '+s+'.\n.render main\npush 78t\ntext 0s\n'
wrap={'esomlivy':emit}
labels={'esomlivy':['EsoML','Single-locale stack machine and text renderer subset / QuickJS']}
def register(reg):
 reg('esomlivy','qjs',['--std','--script','/tools/ivy50648d.js'],controls,'esolangs.org/w/index.php?title=EsoML&oldid=198050')
controls=[('.rom en_US\nRemember that 1 will always be 10.\nRemember that 2 will always be 3.\n.render main\npush 78c\npush 90c\nmmul\ntext 0s\n', '33'), ('.rom en_US\nRemember that 1 will always be 10.\nRemember that 2 will always be 3.\n.render main\npush 90c\npush 78c\nmsub\ntext 0s\n', '8'), ('.rom en_US\nRemember that 1 will always be 10.\nRemember that 2 will always be 3.\n.render main\npush 90c\ncopy\ncomp\ntext 0s\n', '1'), ('.strings en_US\nLet 1 be translated to Yes.\n.render main\ntext 78t\n', 'Yes')]
negative='.rom en_US\nRemember that 1 will always be 10.\nRemember that 2 will always be 3.\n.render main\npush 99c\ntext 0s\n'
