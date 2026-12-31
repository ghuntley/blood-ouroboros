from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def enc(c):
 b=99 if ord(c)>76 else 52
 k=ord(c)-b
 return '~'*(b==99)+('+' if k>=0 else '-')*abs(k)+'.'+('-' if k>=0 else '+')*abs(k)+'~'*(b==99)
def table(d):return d.translate({i:enc(chr(i)) for i in range(128)})
start='+'*52+'~'+'+'*99+'~'
def emit(s):
 assert s.isascii()
 x=Program(start+D.join(map(table,s.split(D)))+'\n');x.raw=s
 return x
def parent(s):
 a,b=s.raw.split(D)
 chars=abc+''.join(k for k,_ in Counter(a+b).most_common() if k not in abc)
 rest='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 letters=abc+rest
 codes=dict(zip(chars,list(letters)+['!'+k for k in letters]+['?'+k for k in letters]))
 def pack(v):return v.translate(str.maketrans(codes))
 swaps=''.join('.split("'+codes[c]+'").join("'+enc(c)+'")' for c in reversed(chars))
 return 'print("'+start+'"+"'+pack(a)+D+pack(b)+'"'+swaps+');\n'
wrap={'eezy56040':emit}
labels={'eezy56040':['Eezy','Two-register labelled machine in ASCII mode / C WASI']}
cases=[('+'*65+'.','A'),('++*~'+'+'*33+'~-1^~.','B'),('0^++*'+'+'*67+'.','C'),(emit('Az\n'),'Az\n')]
bad=['1^','-','?']
def register(reg):reg('eezy56040','sun56040a',[],cases,'esolangs.org/w/index.php?title=Eezy&oldid=173122')
