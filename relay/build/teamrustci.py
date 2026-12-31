from json import dumps
def taurine(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'taurine':taurine}
labels={'taurine':['Taurine','taurine']}
def register(reg):
 reg('taurine','teamrustci',[],[('print(6 * 7)','42\n'),('print("Hi")','Hi\n')],'github.com/ffsonDev/taurine')
