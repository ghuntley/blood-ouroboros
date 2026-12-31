def rlang(s):
 assert ')---"' not in s
 return 'cat(r"---('+s+')---")\n'
wrap={'rlang':rlang}
labels={'rlang':['R','go-embedded-r/r']}
def register(reg):
 reg('rlang','goteamdqrlang',[],[('f <- function(x) x * 7; cat(f(6))','42'),(rlang('abc\n'),'abc\n')],'github.com/go-embedded-r/r')
