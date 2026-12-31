from json import dumps
def ralix(s):
 return ''+dumps(s,ensure_ascii=False)+'\n'
wrap={'ralix':ralix}
labels={'ralix':['Ralix','devRals/Ralix']}
def register(reg):
 reg('ralix',"teamrustmw",[],[('int x = 6; x*7', '42'), ('"Hi"', 'Hi'), ('"a\\nb"', 'a\nb')],'github.com/devRals/Ralix')
