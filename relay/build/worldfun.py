import json
D='__INSERT_TABLE__'
class Source(str):pass
def encode(s):
 assert s.isascii()
 return ''.join('"'+str(n)+'",' for n in s.encode())
def functoid(s):
 t=Source(D.join(map(encode,s.split(D)))+'@\n')
 t.target=s
 return t
def gzlang(t):
 s=t.target
 marker=next(m for m in '#!%&+,-.:@^|~' if m not in s)
 return 'lockedIn msg = '+json.dumps(s.replace(chr(92),marker))+'.replaceAll("'+marker+'", String.fromCharCode(92))\n'+'''cook i = 0
cook out = ""
lockedIn q = String.fromCharCode(34)
stillCookin (i < msg.length) { out = out + q + msg.charCodeAt(i) + q + ","
i++ }
spill(out+"@")
'''
wrap={'functoid':functoid}
labels={'functoid':['Functoid','Ouroboros Church evaluator, quiet subset']}
def register(reg):
 reg('functoid','qjs',['--std','--script','/tools/worldfun/functoid.js'],[
 ('*67.@','42'),('+3(*45).@','23'),('K72.@','7'),('0#9.@','0'),('0|  \n >r7.@','7'),('"H","i",p@','Hi\n'),('"abc".@','10779')],'github.com/bforte/Functoid/tree/233ff3daeb3de3d0b6c5e20d004554404fb55736')
