from goteaml import line
def lao(s):
 assert '\r' not in s
 return 'print this "'+line(s)+'"\n'
wrap={'lao':lao}
labels={'lao':['Lao','HexEye/Lao-Language']}
def register(reg):
 reg('lao','goteameplao',[],[('loop 2 [print this "ok"]','ok\nok\n'),(lao('a"b\nc\n'),'a"b\nc\n')],'github.com/HexEye/Lao-Language')
