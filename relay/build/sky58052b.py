D='__INSERT_TABLE__'
class Code(str):pass
head='[a[#:'
tail='HA:a]][0=#;ims=a;nd;nh;etFecF;t1]'
def burst(s):return s.translate({ord(c):'P'+c+'DI' for c in set(s)})
def encode(d):
 from sky58052c import encode as token
 return burst(token(d))
def ntcm(t):
 p=Code(head+D.join(map(burst,t.split(D)))+tail)
 p.header=head+burst(t.header);p.lookup={k:burst(v) for k,v in t.lookup.items()};p.payload=t.payload;p.tail=tail
 return p
wrap={'ntcm52':ntcm}
labels={'ntcm52':['NTCM','Deterministic multiple-tape states, display, tape motion and erasure / CPython WASI']}
def program(body):return head+body+tail
controls=[(program('PH DIPiDI'.replace(' ','')),'Hi'),(program('PARIPBLE DIRIDI'.replace(' ','')),'AB'),('[a[#:PX:b]|b[X:PERIDILEDIHA:b]][0=#;ims=a;nd;nh;etFecF;t1]','#E'),('[a[#:PXDWPYUPDIDWDIHA:a]][0=#;ims=a;nd;nh;etFecF;t2]','XY')]
negative=program('ERZZ')
def register(reg):reg('ntcm52','python',['-B','/tools/sky58052b/run.py'],controls,'esolangs.org/wiki/NTCM')
