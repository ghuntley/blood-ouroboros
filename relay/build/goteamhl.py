from goteaml import line
def saphire(s):
 assert '"' not in s
 return 'print("'+line(s)+'")\n'
wrap={'saphire':saphire}
labels={'saphire':['Saphire','darwin1224/saphire']}
def register(reg):
 reg('saphire','goteamhlsaphire',[],[('print(2**3)','8.00\n'),('print(3/2)','1.50\n'),(saphire('ab\nc\n'),'ab\nc\n')],'github.com/darwin1224/saphire')
