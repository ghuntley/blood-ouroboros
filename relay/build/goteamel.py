from json import dumps
import goteameh
def qurtc(s):
 return goteameh.qurtc(s)[:-1]+'\r\n'
def kenos(s):
 assert s.endswith('\r\n')
 return 'print('+dumps(s[:-2],ensure_ascii=False)+');\n'
wrap={'kenos':kenos}
labels={'kenos':['Kenos','Mtsakir/Kenos-Hlang']}
def register(reg):
 reg('kenos','goteamelkenos',[],[('fn mul(a,b){ return a * b; } let n = 0; while (n < 6) { n = n + 1; } print(mul(n,7));','42\r\n'),(kenos('abc\r\n'),'abc\r\n')],'github.com/Mtsakir/Kenos-Hlang')
