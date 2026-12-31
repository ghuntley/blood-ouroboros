from goteaml import line
def golan(s):
 parts=line(s).split('"')
 assert chr(10) not in s[:-1]
 return 'print(format("'+('%c'.join('%s' for x in parts))+'",'+',34,'.join('"'+x+'"' for x in parts)+'))\n'
wrap={'golan':golan}
labels={'golan':['Golan','arikui1911/golan']}
def register(reg):
 reg('golan','goteameegolan',[],[('print(6*7)','42\n'),(golan('a"b\n'),'a"b\n')],'github.com/arikui1911/golan')
