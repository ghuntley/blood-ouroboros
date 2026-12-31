import json
D='__INSERT_TABLE__'
class Source(str):pass
def encode(t):
 assert t.isascii()
 return ''.join(str(c)+'!' for c in t.encode())
def forte(s):
 x=Source(D.join(map(encode,s.split(D)))+"\n")
 x.target=s
 return x
wrap={'forte':forte}
labels={'forte':['Forte','daddinuz/forte']}
def register(reg):
 reg('forte','teamrustnw',[],[('6 7 *¡','42\n'),('65!10!','A\n'),('41 1 +¡','42\n'),('100 7 -¡','93\n')],'github.com/daddinuz/forte')
def kimchi(s):
 import teamrustnk
 return teamrustnk.kimchi(s.target)[:-1]+r".replace(/[\s\S]/g,c=>c.charCodeAt(0)+'!')+'10!'"+'\n'
