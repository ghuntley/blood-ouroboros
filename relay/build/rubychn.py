def chain(s):
 assert s.endswith('\n') and s.isascii() and len(s)>2 and not s.startswith('__INSERT_TABLE__')
 return s[0]+'Ò'+s[1:-1]+'Ò\n'
wrap={'chain':chain}
labels={'chain':['Chain','Independent Ruby interpreter (UTF-8 subset)']}
def register(reg):
 reg('chain','ruby',['--disable-gems','/tools/rubychn/main.rb'],[('45¢2¢±Ò','47\n'),('3¢×aÒ','aaa\n'),(chain('hi"\\\n'),'hi"\\\n')],'github.com/ConorOBrien-Foxx/Chain')
