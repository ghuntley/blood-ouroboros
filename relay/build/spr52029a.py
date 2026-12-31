import json
D='__INSERT_TABLE__'
class Stage(str):pass
def stage(payload,left,right,f):
 r=Stage(left+D.join(f(x) for x in payload.split(D))+right)
 r.payload=payload;r.left=left;r.right=right
 return r
def mapping(f):return {i:f(chr(i)) for i in range(128)}
def dec(s):return s.translate(mapping(lambda x:'%03d'%ord(x)))
def impspr(s):
 assert s.isascii()
 return stage(s,'output = 1','\nhalt = 1\n',dec)
# Breadth-first minimal accumulator commands for each byte.
codes={0:''}
for i in range(15):
 for x,ops in list(codes.items()):
  for c,k in zip(',_012345',(1,-1,5,50,97,-200,-5,-50)):
   codes.setdefault((x+k)%256,ops+c)
 if len(codes)==256:break
def eso(s):return s.translate(mapping(lambda c:codes[ord(c)]+'#}'))
def esotwospr(s):
 return stage(s.payload,eso(s.left),eso(s.right)+'@\n',lambda x:eso(dec(x)))
def omspr(s):
 return stage(s.payload,'begin\nprint "'+s.left,s.right[:-1]+'"\nend\n',lambda x:eso(dec(x)))
def haxspr(s):
 q=json.dumps
 swap=str.maketrans({chr(92):"K","K":chr(92),chr(34):"V","V":chr(34)})
 table=','.join(q(eso(dec(chr(i).translate(swap)))) for i in range(128))
 return 'main = putStr # ('+q(s.left)+' ++ concatMap (\\c -> ['+table+'] !! fromEnum c) '+q(s.payload.translate(swap))+' ++ '+q(s.right)+')'
def are(s):return s.translate(mapping(lambda c:'"'+c+','))
def arepospr(s):return stage(s,'','@',are)
def lent(s):return s.translate(mapping(lambda c:'"'+c+"'"))
def lentaspr(s):return stage(s.payload,'$',lent(s.right)+'#',lambda x:lent(are(x)))
def dolspr(s):
 def quote(x):return '『'+x+'』'
 # Use 128 one-based lookups, avoiding literal line separators in unused entries.
 table=' '.join(quote(lent(are(chr(i))) if i>31 else '') for i in range(128))
 assert min(map(ord,s.payload))>=32
 return ('t＝配列！'+table+' 作る。\ns＝'+quote(s.payload)+'。\na＝s！"" 分割。\n'
 'b＝a！「｜x｜t！（（x！文字コード）＋1）読む」加工。\nラベル！（'+quote(s.left)+'＋（b！結合）＋'+quote(s.right)+'）作る。\n')
wrap={f.__name__:f for f in (dolspr,lentaspr,arepospr,haxspr,omspr,esotwospr,impspr)}
def field(d,k):
 if k=='impspr':return dec(d)
 if k in ('esotwospr','omspr'):return eso(dec(d))
 if k=='lentaspr':return lent(are(d))
 if k=='arepospr':return are(d)
 return d
info={
'dolspr':('Dolittle','dolittle.eplang.jp/docs/ref_basic.html','strings, indexed arrays and map blocks',[
 ('s＝『alphabet』。ラベル！（s！2 3 部分）作る。','lph'),('a＝配列！2 3 4 作る。b＝a！「｜n｜n＊2」加工。ラベル！（b！結合）作る。','468'),('ラベル！（『a』＋『b』）作る。','ab')],'ラベル！（no）作る。'),
'lentaspr':('Lenta',88971,'grid, tape and buffer',[
 ('$"A\'#','A'),('$"!: +,#','66'),('$]@,#','1')],'$.'),
'arepospr':('Arepo',90408,'grid, turnstiles and encounter history',[
 ('f.@','15'),('0!.@','1'),('"B,@','B'),('3OO OO.@','3')],'$.'),
'haxspr':('Haxell',121341,'application, list indexing, string mapping',[
 ('main = putStr # ("a" ++ "b")','ab'),('main = putStr # (["x","y"] !! 1)','y'),('main = putStr # concatMap (\\c -> [ "b","a" ] !! (fromEnum c - 65)) "BA"','ab')],'main = putStr # (["a"] !! 2)'),
'omspr':('O-Matrix','cybertester.com/data/ncrunch4.pdf#page=54','benchmark-style arithmetic and console',[
 ('begin\nx=6\nprint x*7\nend','42\n'),('begin\nprint "A"\nprint "B"\nend','A\nB\n'),('begin\nprint 3+2*5\nend','13\n')],'begin\nprint unknown\nend'),
'esotwospr':('Eso2D',101470,'byte tape and directional IP',[
 ('1000#@','A'),('2#,,#@','ac'),('v\n>1*@','50 ')],'x'),
'impspr':('Imprecision',154082,'rational assignments and halt test with decimal byte string mode',[
 ('output=1060+5\nhalt=1','A'),('x=x+1\noutput=1060+x\nhalt=x-5','B'),('output=3201/3\nhalt=1','C')],'output=1/0\nhalt=1')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,r,d,t,e) in info.items()}
def register(reg):
 for k,(n,r,d,t,e) in info.items():
  reg(k,'python',['-B','/tools/spr52029a/'+k+'.py']+(['--string-output'] if k=='impspr' else []),t,'esolangs.org/w/index.php?oldid='+str(r) if isinstance(r,int) else r)
