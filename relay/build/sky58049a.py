# SPDX-License-Identifier: 0BSD
import json,string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Text(str):pass
paths=['j', 'gjf', 'ggjf', 'ggggçjf', 'gggggçíjf', 'gggjf', 'ggggggçííçjf', 'ggggígçjf', 'ggggçgíjf', 'gggggçjf', 'ggggçgjf', 'ggggggçgíçjf', 'gggggçggíçjf', 'gggggçgígçjf', 'ggggígçggçjf', 'ggggííjf', 'ggggíjf', 'gggggçígjf', 'ggggggíçgçjf', 'ggggggçgçjf', 'ggggggçgígçgíçjf', 'ggggggçígçjf', 'ggggçgggçjf', 'ggggggííçgíígçjf', 'ggggíígígçjf', 'ggggggíçígçjf', 'ggggjf', 'gggggçggígçgçjf', 'ggggggçíígçjf', 'ggggggçgígçíjf', 'gggggçgígígçjf', 'ggggggííçííjf', 'ggggggííçíjf', 'ggggggíçíííjf', 'ggggígçggçggçjf', 'gggggçggíçgíjf', 'ggggíígígçíjf', 'ggggggçííçgjf', 'ggggííggçjf', 'ggggíggíçjf', 'gggggçgííjf', 'ggggíggçjf', 'ggggíggííçjf', 'ggggígçgíjf', 'gggggçgíjf', 'ggggggíçííjf', 'ggggíggíííçíjf', 'ggggggíííçjf', 'ggggggíçgçggçjf', 'gggggçgígígçggíçíjf', 'ggggígçgjf', 'ggggggçgçggçjf', 'ggggíggíííçjf', 'ggggggçgígíííííçjf', 'ggggíggííçíjf', 'ggggíígígçííjf', 'ggggíggíííííçjf', 'ggggggííçííggíçjf', 'ggggggííçjf', 'ggggggçígçggçjf', 'ggggíggçgígíííííçjf', 'ggggggíçgçggçgígçjf', 'ggggçgggçggçjf', 'ggggggçgíçgííjf', 'ggggggçgíçgíjf', 'ggggçgígjf', 'ggggíggííçííjf', 'ggggggçgíçggíííjf', 'ggggggçííçggíígçjf', 'ggggíígígçggíçjf', 'ggggíígígçggçjf', 'gggggçgígígçgíjf', 'ggggggíçjf', 'gggggçígggígçíjf', 'ggggíggçggçíjf', 'gggggçgígígçggíçjf', 'gggggçggíígçjf', 'ggggggíçíígíígííííjf', 'ggggggçjf', 'ggggggííçíggííçjf', 'ggggçgíggíííígííçjf', 'ggggggííçíggíçjf', 'gggggçgjf', 'ggggggçgígçígígíííjf', 'ggggíggíçgígçjf', 'ggggggíííçgííígçjf', 'ggggggçíígçggçjf', 'ggggggííçgíííjf', 'gggggçggíçgígíígçjf', 'ggggíggçgígíçjf', 'ggggggçíjf', 'ggggggçgígííçjf', 'ggggçgíggíígííííçjf', 'gggggçggígííçjf', 'ggggíígííjf', 'ggggçgíggíígíííçjf', 'ggggíggçgígçjf', 'ggggíggííííííííçjf', 'ggggggííçííggçjf', 'gggggçggígçígígçjf', 'ggggíggçggíçjf', 'ggggçggjf', 'ggggggííçíggçjf', 'ggggígçggíjf', 'ggggíígígçíggííçjf', 'ggggggííçgííjf', 'ggggggíçíííggçjf', 'ggggggçgígíçjf', 'ggggggíçgígíçjf', 'ggggggíçgçgíjf', 'ggggggíçgçggçggíííçjf', 'ggggggíííçgíígçjf', 'gggggçíggíííjf', 'ggggígçgggííííííçjf', 'ggggggííçíggçíjf', 'ggggggçgígçjf', 'ggggíígíjf', 'gggggçggígíçjf', 'ggggígçgígíígçjf', 'ggggíígígçíggçjf', 'ggggggçgçggçgígçjf', 'ggggígçgggíííííçjf', 'ggggggçgíçgjf', 'ggggggíçíjf', 'ggggggçííçgggçjf', 'ggggggçígçggííígçjf', 'ggggggííçíggçííjf', 'ggggígçgggííçjf']
def u(i):
 x=0;result=''
 for c in '2'+str(i)+'2002':
  if c=='2':result+=';';continue
  y=int(c)
  result+=('0'+'+'*y if 1+y<abs(y-x) else ('+' if y>=x else '-')*abs(y-x))+'.'
  x=y
 return result
def dv(i):
 from teamrustoi import literal
 return ''.join((c+',1,1,1,-2\n') for c in ('0',literal(i)[1:]) if c)
def abc(i):
 from ivy50633a import trit
 return 'aaa'+trit(i%26)+trit(i//26)+'ccccab'
def xyz(i):
 z=abc(i)
 return ''.join('aah'+z[j:j+5] for j in (0,5,10))
def nyb(i):return '%06X'%i
fn=dict(ubl49=u,divrac49=dv,nyb49=nyb,alm49=paths.__getitem__,xyz49=xyz)
def dyn(d,k):return d.translate({i:fn[k](i) for i in range(128)})
def build(t,k,raw,head='',tail='\n'):
 v=Text(head+D.join(dyn(x,k) for x in raw.split(D))+tail)
 v.raw=raw;v.k=k
 return v
def ubl(s):return build(s,'ubl49',s.payload,'**','')
def div(s):
 trite=s.startswith('5')
 t=build(s,'divrac49',s.target,'5,1,1,1,-2\n' if trite else '','76,1,1,1,-2\n' if trite else '')
 t.trite=trite;return t
def lock(s):
 from teamrustoi import locksmith
 z=Text(locksmith(s)[:-1]);z.target=s;return z
def abcstage(s):
 z=Text(D.join(x.translate({i:abc(i) for i in range(128)}) for x in s.split(D)));z.raw=s;return z
def letters(s):return build(s,'xyz49',s.raw)
def nybble(s):return build(s,'nyb49',s,'00')
def laundry(s):return build(s,'alm49',s)
def pack(v,avoid=''):
 chars=collections.Counter(v.raw.replace(D,'')+A)
 taboo=set(A+avoid+''.join(fn[v.k](ord(c)) for c in chars))
 avail=''.join(c for c in string.ascii_letters+'_:;!%@~&' if c not in taboo)
 tags=iter(list(avail[:-4])+[a+b for a in avail[-4:] for b in avail[:-4]])
 mapping={c:next(tags) for c,_ in chars.most_common()}
 data=D.join(x.translate(str.maketrans(mapping)) for x in v.raw.split(D))
 rules=[(c,mapping[c]) for c in A]+[(mapping[c],fn[v.k](ord(c))) for c in sorted(chars,key=lambda c:(-len(mapping[c]),chars[c]))]
 return data,rules
def plain(v):
 body,rules=pack(v,':')
 return 'set item "**'+body+'"\ntrans item ['+','.join(a+':'+b for a,b in rules)+'] item\nout item\n'
def tama(v):
 from teamrustoi import tamashii
 class Foo:target=v.raw
 t=tamashii(Foo())
 if not v.trite:t=t.strip()+'.slice(0,-1)\n'
 if v.trite:t="kataru '5,1,1,1,-2\\n'+("+t[7:].strip()+" )+'76,1,1,1,-2'\n"
 a,b=t.split("('"+'!'.join(__import__('teamrustoi').TABLE)+"'")
 return a+"('"+'!'.join(dv(i).replace('\n',r'\n') for i in range(256))+"'"+b
def node(v):
 from teamjsha import nodeon
 q=nodeon(v.raw+'\n')[6:-3]
 table=json.dumps([xyz(i) for i in range(128)],separators=(',',':'))
 return "fn f(c){return "+table.replace(chr(34),chr(39))+"[c.charCodeAt(0)]} print("+q+".split('').map(f).join('')) \n"
def blue(v):
 body,rules=pack(v)
 def lit(x):return '+'.join('chr('+str(ord(c))+')' for c in x)
 return "update var:msg (in='00'+'"+body+"'"+''.join(".replace("+lit(a)+","+lit(b)+")" for a,b in rules)+")\nsay=msg\n"
def quill(v):
 body,rules=pack(v)
 lines=['let row = '+json.dumps(body)]
 for i in range(0,len(rules),12):
  expr='row'
  for a,b in rules[i:i+12]:expr='regex_replace("'+a+'",'+expr+',hex_decode("'+b.encode().hex()+'"))'
  lines.append('row = '+expr)
 return '\n'.join(lines+['print(row)',''])
wrap=dict(ubl49=ubl,divrac49=div,nyb49=nybble,alm49=laundry,xyz49=letters)
prior=dict(plaincore=plain,tamashii=tama,locksmith=lock,quillrun=quill,bluestar=blue,nodeon=node,abclang33=abcstage)
spec={
'ubl49':('UBLANG','Dual integer accumulators with zero-triggered restart','UBLANG',156814,[
 ('+++++--.','3'),('***++;/;.','322'),('+0.**1;','00'),('++++*.-;','41')],'3'),
'divrac49':('Divrac','Reduced rational division, indirect memory and computed jumps','Divrac',80748,[
 ('6,1,1,7,-2','42'),('6,8,3,2,0\n[0],1,1,1,-2\n[1],1,1,1,-2','12'),('2,1,1,1,-1\n3,1,1,1,-2\n-1,1,1,1,-2','2'),('42,1,1,1,5\n5,1,1,1,1\n[[1]],1,1,1,-2','42')],'1,1,1,1,-3'),
'alm49':('Albanian Laundry Machine','Square plus one, cube root, aliquot sum, tape and character output','Albanian_Laundry_Machine',116034,[
 ('ggggçggj','e'),('ggggíj','\x10'),('ggggçgg]ggggçgj{j','\ne')],'{'),
'nyb49':('Nybble','Six-nybble Unicode, positive real integer variables and arithmetic','Nybble',156329,[
 ('0000004800006900000A','Hi\n'),('3C000F00050064C000F00050012C0002C000','77'),('3C001F00050066C001F00050072C0012C001','4242'),('0001F603','😃')],'000011'),
'xyz49':('Xyz','Eight-letter instructions, function calls, comments and five-letter output','Xyz',124949,[
 ('aahhelloaahworldaaiaaaaa','helloworld'),('aaeFOCaaaahAppleaafaaaaaaagFOCaaaagFOCaa','AppleApple'),('aazNOPxxaabOPYYYaahtreesaaiaaaaaaahmetal','trees')],'aagAACaa')}
labels={k:[n,desc+' / WASI C'] for k,(n,desc,*_) in spec.items()}
def register(reg):
 for k,(n,desc,title,r,tests,bad) in spec.items():
  reg(k,'sky58049a',[k],tests,'esolangs.org/w/index.php?title='+title+'&oldid='+str(r))
