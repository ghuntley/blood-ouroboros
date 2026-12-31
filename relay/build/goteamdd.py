from json import dumps
def wwlang(s):return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'wwlang':wwlang}
labels={'wwlang':['Lang (wwxodus)','wwxodus/lang']}
def register(reg):
 reg('wwlang','goteamddwwlang',[],[('print(6*7);','42'),(wwlang('abc\n'),'abc\n')],'github.com/wwxodus/lang')
