from json import dumps
def suicide(s):
 t=s.removesuffix('\n')
 assert '\n' not in t
 return ('<<' if t!=s else '<')+'*vAA:'+dumps(t)+'\n'
def ksy(s):
 return "meta:\n  id: demo\ninstances:\n  result:\n    value: '"+dumps(s).replace("'","''")+"'\n"
def nihon(s):
 assert '[改行]' not in s
 return 'プリント '+dumps(s.replace('\n','[改行]'))+'\n'
def unql(s):return 'query Q1 := select {result: E} where {entry: E} in {entry: '+dumps(s)+'}\n'
def duck(s):return '0: output('+dumps(s)+');\n'
wrap=dict(suicide36=suicide,nihon36=nihon,ksy36=ksy,unql36=unql,ducktime36=duck)
labels={k:[name,desc+' subset / CPython WASI'] for k,name,desc in [
 ('suicide36','Suicide','Two-letter variable arithmetic and output'),
 ('nihon36','日本語','Japanese declarations, substitution and counted repetition'),
 ('ksy36','Kaitai Struct','KSY named value instances and expression evaluation'),
 ('unql36','UnQL','Buneman tree pattern binding and selection'),
 ('ducktime36','D.U.C.K.','Logical clock, assignments and conditional jumps')]}
def kval(expr):return "meta:\n  id: test\ninstances:\n  result:\n    value: "+expr
tests={
 'suicide36':[('*vAA:7\n*vBB:3\n<*vCC:vAA*vBB','21'),('*vAB:5\nvAB-:2\n<<vAB','3\n'),('<*vAB:"ab"\n<vAB','abab')],
 'nihon36':[('定義 天 です 7 として 整数\nさせる 天 マイナス 1\nプリント "{天}[改行]"','6\n'),('3回繰り返す{プリント "a"}','aaa'),('定義 星 です 3 として 整数\n人=星+星\nプリント 人','6')],
 'ducktime36':[('0: x = 4;\n1: x += 5;\n2: output(x);','9'),('0: x = 3;\n1: if(x == 3) D.U.C.K.goto(3);\n2: output(0);\n3: output(1);','1'),('0: D.U.C.K.wait(5);\n1: D.U.C.K.send(0);\n2: output("ok");','ok')],
 'ksy36':[(kval('7 + 3 * 5'),'22'),(kval('"water".length'),'5'),(kval('x + x')+'\n  x:\n    value: 5','10')],
 'unql36':[('query Q := select {result: X} where {a: X} in {b: "ignored", a: "yes"}','yes'),('query R := select {result: X} where {a: {b: X}} in {a: {b: "ok"}}','ok'),('query Q := select {result: X} where {a: X} in {c: "nothing"}','')]}
bad=dict(suicide36='<vAZ',nihon36='プリント 未知',ksy36=kval('x'),unql36='query Q := select {result: X} where {a: B} in {a: "x"}',ducktime36='0: output(foo);')
def register(reg):
 from urllib.parse import quote
 for k,(n,_) in labels.items():
  ref={'ksy36':'doc.kaitai.io/user_guide.html','unql36':'pldb.io/concepts/unql.html'}.get(k,'esolangs.org/wiki/'+quote(n))
  reg(k,'python',['-B','/tools/arc49736a/run.py',k],tests[k],ref)

D='__INSERT_TABLE__'
def keymap():
 values={i:str(i) for i in range(10)}
 for n in range(10,128):
  candidates=[values[n-1]+'p']
  for j in range(2,n):
   candidates.append(values[n-j]+values[j]+'a')
   if n%j==0:candidates.append(values[n//j]+values[j]+'m')
  values[n]=min(candidates,key=len)
 return {n:v+'o' for n,v in values.items()}
mapping=keymap()
def encode(s):
 assert s.isascii()
 return s.translate(mapping)
class Encoded(str):pass
def mashed(s):
 t=Encoded(D.join(encode(p) for p in s.split(D)))
 t.origin=s
 return t
def umka(s):
 assert isinstance(s,Encoded)
 return 'fn main() {\n s := '+dumps(s.origin)+'\n tab := [128]str{'+','.join(map(dumps,mapping.values()))+'}\n for i := 0; i < len(s); i++ {\n  printf("%s", tab[int(s[i])])\n }\n}\n'
wrap['mashed36']=mashed
labels['mashed36']=['9f87m4atttaaaou;','Mashed Potatolang stack arithmetic and output subset / CPython WASI']
tests['mashed36']=[('67m.','42'),('88mpo','A'),('3cm2a.','11'),('4ca.','8')]
bad['mashed36']='m'
