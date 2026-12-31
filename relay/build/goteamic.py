from json import dumps
def dasel(s):
 return dumps(s,ensure_ascii=False)+'\n'
wrap={'dasel':dasel}
labels={'dasel':['Dasel','TomWright/dasel']}
def register(reg):
 reg('dasel','goteamicdasel',[],[('"abc".toUpper()','ABC'),('6*7','42'),(dasel('a"b\\c\n'),'a"b\\c\n')],'github.com/TomWright/dasel')
