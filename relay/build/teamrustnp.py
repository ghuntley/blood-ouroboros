def stabis(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return '"'+s[:-1]+'" println\n'
wrap={'stabis':stabis}
labels={'stabis':['Stabis','The-Amadeus-Project/Stabis']}
def register(reg):
 reg('stabis','teamrustnp',[],[('1 create_stack 6 7 * println','42\n'),('"Hi" print','Hi'),('1 2 + println','3\n'),('1 2 + 4 * print','12')],'github.com/the-amadeus-project/stabis')
def twicelang(s):
 from json import dumps
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=True)[1:-1].replace('\\"',r'\u0022').replace('`',r'\u0060').replace('$',r'\u0024')
 return "println(`"+text+"`);\n"
def pyntree(s):
 from json import dumps
 assert s.endswith('\n') and s.isascii()
 return 'P'+dumps(s[:-1]).replace(chr(96),r'\u0060')
