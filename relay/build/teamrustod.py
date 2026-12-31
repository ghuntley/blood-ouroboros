from goteamw import single
D='__INSERT_TABLE__'
class Source(str):pass
def encode(t):
 assert t.isascii()
 return ''.join(f'push {c}\nprint_char\n' for c in t.encode())
def fifth(s):
 x=Source(D.join(map(encode,s.split(D))))
 x.target=s
 return x
def krasl(s):
 return 'print('+single(s.target)+r".split('').map(c=>'push '+c.charCodeAt(0)+'\nprint_char').join('\n'))"+'\n'
wrap={'fifth_brno':fifth}
labels={'fifth_brno':['Fifth','brno-hof/fifth']}
def register(reg):
 reg('fifth_brno','teamrustod',[],[('push 40\npush 2\nadd\nprint_char','*'),('push 65\nprint_char','A'),('push 21\ndup\nadd\nprint_byte','42'),('push 66\ndup\nprint_char\nprint_char','BB')],'github.com/brno-hof/fifth')
