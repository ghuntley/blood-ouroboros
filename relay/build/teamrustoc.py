D='__INSERT_TABLE__'
class Source(str):pass
def encode(t):
 assert t.isascii()
 return ''.join(str(c)+',' for c in t.encode())
def oddscript(s):
 assert s.isascii() and s.endswith('\n')
 # Initialize every referenced slot, including all possible hex table bytes.
 init=''.join('>'+str(c)+'\n='+str(c)+'\n' for c in sorted(set((s+'0123456789abcdefX').encode())))
 x=Source(init+'s'+D.join(map(encode,s[:-1].split(D)))+'\n')
 x.target=s
 x.init=init+'s'
 return x
def jojo(s):
 import teamjsbn
 pre=teamjsbn.jojo(s.init+'\n')[:-2]
 val=teamjsbn.jojo(s.target).split("\nput(",1)[1][:-2]
 return pre+'+'+val+r".replace(/[\s\S]/g,c=>c.charCodeAt(0)+','))"+'\n'
wrap={'oddscript':oddscript}
labels={'oddscript':['Oddscript','Se4mless/Oddscript']}
def register(reg):
 reg('oddscript','teamrustoc',[],[('=6\n>1\n=7\n*0\n<\n','42\n'),('=65\n>1\n=66\ns1,0,0\n','BAA\n'),('=12\n>1\n=45\n-0\n<\n','33\n'),('=42\ns0\n','*\n')],'github.com/Se4mless/Oddscript')
