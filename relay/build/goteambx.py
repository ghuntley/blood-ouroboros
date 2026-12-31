from goteaml import line
def azlang(s):
 assert '"' not in s
 return 'say "'+line(s)+'"\n'
wrap={'azlang':azlang}
labels={'azlang':['az-lang','henrydennis/az-lang']}
def register(reg):
 reg('azlang','goteambxazlang',[],[('set n to 6\nsay n plus 36','42\n'),(azlang('abc\n'),'abc\n')],'github.com/henrydennis/az-lang')
