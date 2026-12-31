import json
D='__INSERT_TABLE__'
class Source(str):pass
def encode(t):
 assert t.isascii()
 return ''.join(f'toss {c} catch joke ' for c in t.encode())
def juggle(s):
 x=Source(D.join(map(encode,s.split(D)))+'\n')
 x.target=s
 return x
def ken(s):
 return 'print('+json.dumps(s.target)+".split('').map(c=>'toss '+c.charCodeAt(0)+' catch joke ').join(''))\n"
wrap={'juggle':juggle}
labels={'juggle':['Juggle','zphixon/juggle']}
def register(reg):
 reg('juggle','teamrustoe',[],[('toss 40 catch toss 2 catch plus curse','42'),('toss 65 catch joke','A'),('toss 66 catch recatch joke joke','BB'),('toss 6 catch toss 7 catch times curse','42')],'github.com/zphixon/juggle')
