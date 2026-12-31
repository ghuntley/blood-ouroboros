from json import dumps
def saru(s):return 'fn emit() -> bytes:\n    return '+dumps(s,ensure_ascii=False)+'\n'
wrap={'saru':saru}
labels={'saru':['Saru','saru-lang/saru']}
def register(reg):
 reg('saru','goteamdssaru',[],[('fn emit() -> int:\n    return 6*7\n','42'),(saru('abc\n'),'abc\n')],'github.com/saru-lang/saru')
