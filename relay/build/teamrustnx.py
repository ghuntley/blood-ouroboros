import json
D='__INSERT_TABLE__'
class Source(str):pass
def encode(t):
 assert t.isascii()
 return ''.join(str(c)+'&#' for c in t.encode())
def garrote(s):
 x=Source(D.join(map(encode,s.split(D)))+"\n")
 x.target=s
 return x
wrap={'garrote':garrote}
labels={'garrote':['Garrote','caelondev/garrote']}
def register(reg):
 reg('garrote','teamrustnx',[],[('40 2+&','*'),('65&#10&','A\n'),('66~&#&','BB'),('100 7-&',']')],'github.com/caelondev/garrote')
def mommyscript(s):
 assert s.target.endswith('\n')
 return 'remember darling data: sweetheart = '+json.dumps(s.target)+r".replace(/[\s\S]/g,c=>c.charCodeAt(0)+'&#');whisper(data);"+'\n'
