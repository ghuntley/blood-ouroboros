def toybars(s):
 assert '"' not in s and '\n\n' not in s
 return 'print("'+s+'")\n'
wrap={'toybars':toybars}
labels={'toybars':['ToyLang (Max Barsukov)','maxbarsukov/toylang']}
def register(reg):
 reg('toybars','ruby',['--disable-gems','/tools/rubytoy/main.rb'],[('print(6 * 7)','42'),('x = 10\nif x > 2:\n  print(x + 2)\n','12'),(toybars('a🐍\\\n'),'a🐍\\\n')],'github.com/maxbarsukov/toylang')
