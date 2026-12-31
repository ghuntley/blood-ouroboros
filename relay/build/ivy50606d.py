D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def encode(s):return s.translate({i:'PT%dE:'%i for i in range(128)})
def emit(s):
 assert s.isascii()
 x=Program(D.join(map(encode,s.split(D)))+'EDE\n');x.raw=s
 return x
def bridge(s):
 text=s.raw
 def q(v):return '"'+v.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"'
 def rep(x,y):return 's=replacestring(s,'+q(x)+','+q(y)+');'
 chars=set(text.replace(D,abc))
 special='0123456789PTE:'
 assert '^' not in chars and '*' not in chars
 tokens={c:'^'+'*'*(i+1)+'^' for i,c in enumerate(special)}
 src='s='+q(text)+';'
 for c in special:src+=rep(c,tokens[c])
 for c in sorted(chars-set(special)):src+=rep(c,encode(c))
 for c in special:src+=rep(tokens[c],encode(c))
 return src+'?s+"EDE";\n'
wrap={'cdeplus06':emit}
labels={'cdeplus06':['CDE2+','Cell arithmetic and ASCII output interpreter / QuickJS']}
def register(reg):
 reg('cdeplus06','qjs',['--std','--script','/tools/ivy50606d.js'],[
 ('MV60T1E:MV5T2E:AD1T2T3E:Pt3E:EDE','A'),
 ('MV70T3E:mv68T3E:Pt3E:CC3E:EDE','D'),
 ('MV80T1E:MV4T2E:SB1T2T3E:Pt3E:EDE','L'),
 ('PT72E:PT105E:EDE','Hi')
 ],'esolangs.org/wiki/CDE2%2B')
bad=[b'MV1T1E:MV2T1E:EDE',b'Pt3E:EDE',b'mv1T2E:EDE']
