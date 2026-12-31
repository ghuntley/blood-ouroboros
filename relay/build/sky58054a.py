import json,string
A='0123456789abcdefX'
D='__INSERT_TABLE__'
q=json.dumps
def trans(s,fn):return s.translate({ord(c):fn(c) for c in set(s)})
class Code(str):pass
def comments(f):
 def wrap(x):return '#.\n'+f(x)+'#(((('
 return wrap
def zeryx(s):
 assert s.startswith('#.\n') and s.endswith('#((((')
 return s[-4:]+s[:-4]
def lit(c):
 if c in '[]\n ':return '-!B-'+chr(ord(c)+33)+':<'
 return '-'+c+'<'
def jl(s):return trans(s,lit)
# Preserve the existing rec501 register numbers and table code. For uncommon
# static characters take a short excursion from the closest initialized byte.
def recurse(s):
 import sun56001a as rec,re
 r=rec.recurse(s)
 initial={len(a):b for a,b in re.findall(r'([+]+)([a-z])',r.init)}
 ops={}
 for key,v in r.ops.items():
  if 'z:z' in v:
   value=v.index('z')
   c=min(initial,key=lambda x:abs(x-value))
   u='+'*(value-c)+'-'*(c-value)
   nv=initial[c]+u+'z:z'+u.translate(str.maketrans('+-','-+'))+initial[c]
   if len(nv)<len(v):v=nv
  ops[key]=v
 def block(t):return ' '.join(ops[x] for x in t)
 a,b=r.data.split(D)
 t=rec.Program('['+r.init+' '+block(a)+' '+D+' '+block(b)+']\n')
 t.init=r.init;t.data=r.data;t.ops=ops
 return t
def init(s):return '['+s.init
def jlwords(s):return ' '.join(map(lit,s))
def init_expr(s):
 keys=' '.join(chr(96)+k+"' ["+lit(k)+']' for k in sorted(set(init(s))))
 return 'fold [concat swap] map [at swap dict ['+keys+']] graphemes '+chr(96)+init(s)+"'"

def jil(s):
 assert s.startswith('['+s.init+' ') and s.endswith(']\n')
 a,b=s.data.split(D)
 def words(v):return ' '.join(jl(' '+s.ops[c]) for c in v)
 t=Code('['+jlwords(init(s))+' '+words(a)+' '+D+' '+words(b)+' '+jl(']\n')+']\n')
 t.src=s
 return t
def taka(t):
 s=t.src
 # Taka's displayed block puts spaces between consecutive quotation words.
 keys=' '.join(chr(96)+k+"' ["+jl(' '+v)+']' for k,v in s.ops.items())
 return 'show concat concat '+init_expr(s)+' fold [concat swap] map [at swap dict ['+keys+']] graphemes '+chr(96)+s.data+"' ["+jl(']\n')+']\n'
def wheel(c):
 bits=format(ord(c),'08b')
 # At D. Emit a bit via D/E, then skip H by executing G.
 return ''.join(('10' if b=='0' else '01')+'010000' for b in bits)
def atw(s):
 assert s.isascii()
 t=Code('001'+D.join(trans(x,wheel) for x in s.split(D))+'0000011')
 t.src=s
 return t
def mops(t):
 # Quoted strings must fit in an ordinary Forth literal. Use one-byte
 # identifiers for unsafe characters; the CASE uses their original outputs.
 chars=sorted(set(t.src.replace(D,'')+A))
 extra=iter(c for c in string.ascii_letters+string.digits+'+-=.?_%!#&$()*:;[]' if c not in A)
 names={c:c if c in A else next(extra) for c in chars}
 body=D.join(x.translate(str.maketrans(names)) for x in t.src.split(D))
 ops=' '.join(str(ord(k))+' of ." '+wheel(c)+'" endof' for c,k in names.items())
 return ': bits bounds ?do i c@ case '+ops+' endcase loop ; ." 001" s" '+body+'" bits ." 0000011"'
header=' 1 4 1\nW c #FFFFFF\nG c #00FF00\nT c #808080\nK c #000000\n'
def pixels(c):
 prev=0;ops='G'
 for b in format(ord(c),'08b'):
  ops+=('T' if int(b)!=prev else 'W')+'K';prev=int(b)
 return ops
def raster(s):return '! XPM2\n'+str(len(s)*17)+header+trans(s,pixels)+'\n'
class Bitmap(Code):
 def replace(self,k,v,*args):
  if k!=D:return super().replace(k,v,*args)
  return raster(self.src.replace(D,v+'":'+str(len(v)-1)))
def bitmap(s):
 assert s.isascii()
 a,b=s.split(D)
 t=Bitmap('! XPM2\n'+str(len(s)*17)+header+trans(a,pixels)+D+trans(b,pixels)+'\n')
 t.src=s
 return t
def brl(t):
 s=t.src
 vector=' '.join(q(pixels(chr(i))) for i in range(128))
 return ('[(define d "'+D+'")(define s (string-append '+q(s.left)+' d "\\":" (number->string (- (string-length d) 1)) '+q(s.right)+'))]'
         +'! XPM2\n[(* 17 (string-length s))]'+header+'[(define palette (vector '+vector+'))(apply string-append (map (lambda (c) (vector-ref palette (char->integer c))) (string->list s)))]\n')
def numeric(s,offset=0):
 return ','.join('"%d":%d'%(i,ord(c)) for i,c in enumerate(s,offset+1))
class Document(Code):
 def replace(self,k,v,*args):
  if k!=D:return super().replace(k,v,*args)
  text=self.src.replace(k,v)
  return '{"output":{'+','.join(numeric(text[i:i+16384],i) for i in range(0,len(text),16384))+'}}'
def powder(s):
 assert s.isascii()
 a,b=s.split(D)
 t=Document('{"output":{'+numeric(a)+','+D+','+numeric(b,len(a))+'}}')
 t.src=s
 return t
def postscript(t):
 from blocks import ps
 lit=ps(t.src)[:-7]
 return r'({\042output\042:{) print /i 0 def '+lit+' { /i i 1 add def 1 i lt {(,) print} if (\\042) print i 12 string cvs print (\\042:) print 12 string cvs print } forall (}}) print\n'
wrap=dict(jil54=jil,atw54=atw,bitrax54=bitmap,powder54=powder)
bridges=dict(rec501=recurse,taka501=taka,mops53840=mops,brl22=brl,postscript=postscript)
def table(d,k):
 if k=='atw54':return trans(d,wheel)
 if k=='jil54':
  from sun56001a import regs,send
  return trans(d,lambda c:jl(' '+send(regs[c]))+' ')[:-1]
 return d

def xpm(*rows):
 return ('! XPM2\n%d %d 6 1\nW c #FFFFFF\nG c #00FF00\nT c #808080\nK c #000000\nB c #0000FF\nR c #FF0000\n'%(len(rows[0]),len(rows))+'\n'.join(rows)+'\n')
o='010000000';z='100000000';stop='0000011'
examples={
 'zeryx54':[('(.)','. )('.replace(' ','')),('((((((.','.(((((('),('(#(.','(.(#'),('(#.data','#.data(')],
 'jil54':[('-!A- .<','A'),('-!B-b:<','A'),('-Z<!^-Q<','ZQ'),('-A/\n  <','A')],
 'bitrax54':[(xpm('K'+'TK'*7),'U'),(xpm('TGK'+'RK'+'GK'+'RK'+'GK'+'RK'+'GK'+'RK'),'U'),(xpm('WB',*(['KW']*8)),'\x00')],
 'atw54':[('001'+z*8+stop,'\x00'),('00001000011'+z+o+z*5+o+stop,'A'),('001'+'10010000'*2+'01010000'*2+'10010000'*4+stop,'0'),('1','')],
 'powder54':[('{"input":42,"output":\'input\'}','42'),('{"idx":2,"T":{"1":5,"2":7},"output":"T".\'idx\'}','7'),('{"a":{"v":88},"output":{"1":"a"."v","2":89}}','XY')]
}
negative={'jil54':'-','zeryx54':'?','bitrax54':xpm('X'),'atw54':'1002','powder54':'{"output":{"2":5}}'}
spec={
 'jil54':('Jil','157872','Grid, target, registers, turns and ASCII output'),

 'atw54':('Advance The Wheel!','147712','Nine-command wheel and indexed bit queues'),
 'powder54':('Powder','95114','Tag tables, lookup paths, references and indexed text output'),
 'bitrax54':('BiTrax','106495','XPM2 bitmap, directional branches and bit tape')}
labels={k:[n,d+' subset / C WASI'] for k,(n,r,d) in spec.items()}
extras={
 'brl22':[('[(number->string (* 7 6))]','42'),('[(vector-ref (vector "a" "b") 1)]','b'),('[(apply string-append (map (lambda (x) (number->string (char->integer x))) (string->list "Hi")))]','72105')],
 'mops53840':[(': xyz bounds ?do i c@ emit loop ; s" Cat" xyz','Cat'),(': f dup * ; 9 f .','81 '),(': foo bounds ?do i c@ case 97 of ." A" endof 98 of ." z" endof endcase loop ; s" aba" foo','AzA')],
 'postscript':[('(AB) { 1 add = } forall','66\n67\n'),('5 7 mul 4 string cvs print','35'),('/k 0 def (aC) { /k k 1 add def 1 k lt {(;) print} if k 5 7 add string cvs print (:) print 12 string cvs print } forall','1:97;2:67')]
}
def register(reg):
 for k,(n,rev,d) in spec.items():reg(k,'sky58054a',[k],examples[k],'esolangs.org/w/index.php?oldid='+rev)
 import arc53840a,spr52022a
 def upgrade(k,vm,args,t,ref):
  if k in extras:reg(k,'python',['-B','/tools/sky58054a/'+k+'.py'],t+extras[k],ref)
 arc53840a.register(upgrade);spr52022a.register(upgrade)
 upgrade('postscript','python',[],[('/square {dup mul} def 7 square =','49\n'),('3 {(ha) print} repeat','hahaha')],'www.adobe.com/jp/print/postscript/pdfs/PLRM.pdf')
