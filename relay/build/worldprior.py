import json
D='__INSERT_TABLE__'
class Generated(str):pass
def encode(s):
 assert s.isascii()
 return ''.join('2 1 0 '+str(n)+' ' for n in s.encode())
def resplicate(s):
 x=Generated(D.join(map(encode,s.split(D))))
 x.source=s
 return x
wrap={'resplicate':resplicate}
labels={'resplicate':['ResPlicate','Original queue interpreter with I/O extension']}
def register(reg):
 reg('resplicate','qjs',['--std','--script','/tools/worldprior.js'],[
 ('4 1 0 65','A\x00'),('2 3 0 65','AAA'),('2 1 0 65 0 66','BA'),('4 2 0 65 0 66','ABAB'),('2 0 0 66 0 42','*')],'github.com/TryItOnline/ResPlicate')
def erde(s):
 import rubyra
 target=rubyra.erde(s.source)[6:-2]
 return "local function enc(c) { return '2 1 0 '..string.byte(c)..' ' } io.write((string.gsub("+target+"..string.char(10),'.',enc)))\n"
