import string,json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
prefix='V'+'I'*64+'C'
def glyph(c):
 n=ord(c)-64
 return 'O'+('D'*(-n) if n<0 else 'I'*n)+'E'
def enc(s):return s.translate({ord(c):glyph(c) for c in set(s)})
class Echo(str):pass
def emit(s):
 assert s.isascii()
 t=Echo(prefix+D.join(map(enc,s.split(D))))
 t.raw=s
 return t
def producer(t):
 chars=sorted(set(t.raw.replace(D,''))-set(A))
 pool=[x+y for x in "ghij" for y in "klmnopqrstuvwxyz"]
 assert len(chars)<=len(pool)
 lut=dict(zip(chars,pool))
 body=D.join(x.translate(str.maketrans(lut)) for x in t.raw.split(D))
 code=json.dumps(body)
 for c in chars+list(A):
  code+='.replace('+json.dumps(lut.get(c,c))+','+json.dumps(glyph(c))+')'
 out=json.dumps(prefix)+'+'+code+'\n'
 return D.join(x.translate({ord(c):'\\u%04x'%ord(c) for c in 'VCOD'}) for x in out.split(D))
wrap={'vecho48':emit}
labels={'vecho48':['VØID::ECHO','ASCII echo, store, swap and inversion profile / C WASI']}
negative='VID?'
tests=[('V'+'I'*65+'CEIIEOE','ACA'),(prefix+'IE~II~E','A?'),(prefix+'II!EI!EN','@B\n'),('VIINE','\n\x02')]
def register(reg):
 import atlas27b
 reg('ognl','python',['-B','/tools/sun56048b/ognl.py'],atlas27b.controls+[('"aab".replace("a","xy")','xyxyb')],'commons.apache.org/dormant/commons-ognl/language-guide.html')
 reg('vecho48','sun56048b',['vecho48'],tests,'esolangs.org/w/index.php?title=V%C3%98ID::ECHO&oldid=195547')
