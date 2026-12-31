import json,string,re
D='__INSERT_TABLE__'
class Source(str):pass
def attach(s,text):
 t=Source(text);t.original=s
 return t
dynamic={'topline03','smg403','dewey03','celsee03'}
def cel(n):
 a,b=divmod(n,9)
 return '6'+str(b)+'B9'*a+'9'
codes={n:cel(n) for n in range(128)}
def top(s):
 return ''.join('~%03d='%v for v in s.encode())
def table(d,k):
 if k=='topline03':return top(d)
 return d.translate(codes)
def cell(s):
 assert s.isascii()
 return attach(s,'660'+D.join(v.translate(codes) for v in s.split(D)))
def dewey(s):
 assert s.startswith('660')
 return attach(s.original,'000.660 '+s[3:])
def smg(s):
 assert '"' not in s
 return attach(s.original,'S"'+s+'"@.0.')
def oot(s):
 raw=s.original
 alpha=string.ascii_letters+string.digits+'_'
 char={x:x for x in alpha}
 extras=iter("!$%&'()*+,-./;?[]^|"+''.join(chr(i) for i in range(161,255)))
 for x in sorted(set(raw)-set(alpha),key=lambda c:(c!=chr(92),c)):char[x]=next(extras)
 rules=['~'+v+'::='+codes[ord(k)]+'~' for k,v in char.items()]
 return 'import stdio\n'+'\n'.join(rules)+'\n~>::="@.0.\n@START::={TextOutput}S"000.660 \n\n@START~'+raw.translate(str.maketrans(char))+'>'
def topline(s):
 return attach(s,D.join(map(top,s.split(D)))+'_')
def mime(s):
 raw=s.original
 chars=set(raw.encode())|set(b'0123456789abcdefX')
 assert min(chars)>=10
 lookup=''.join('"%03d"(%d)<'%(n,n) for n in sorted(chars))
 body=';(2)>($)>(3,0)<126xPut'+''.join('(3,1)%d<(3)>($)>xPut'%j for j in range(3))+'61xPut(2,1)1+<(1)>(2,1)=(?)(,0)_1?:'
 def put(t):
  if not t:return ''
  if len(t)==1 and t in '\n"':return ''.join('%dxPut'%x for x in top(t).encode())
  return '"'+t+'"(0)<(1)$<(2,1)0<'+body
 return '(2)2,(3)2,'+lookup+''.join(map(put,re.split('([\n"])',raw)))+'95xPut'
def question(s):
 assert ' 5' not in s
 return '$??$$ 1 51?\n$? 5 '+s+' 5'
def backway(s):return '♅('+json.dumps(s,ensure_ascii=False)+')'
smgname='SMG4: Mario Gets His PINGAS Stuck In The Door'
wrap=dict(backway03=backway,question03=question,topline03=topline,smg403=smg,dewey03=dewey)
spec={
'backway03':('Backway',132540,'Printing, bit predicates and binary literals',[('♅("Hi")','Hi'),('♅(6℥5)','1'),('♅(4℥7)','0'),('♅(⌧)♅(⎈)','01')]),
'question03':('? $51=',79751,'Local numeric bindings, guarded text output',[('$? 5 Hello World! 5','Hello World!'),('51az? 5 a 5 =0\n$??$$ a 51?\n$? 5 skipped 5',''),('51az? 5 x 5 =1\n$??$$ x 51?\n$? 5 OK 5','OK')]),
'topline03':('Topline',75739,'Count, polarity, memory and repeat loops',[('72=~105=_','Hi'),('6^~*1-3!_','4'),('(3`2)!_','6')]),
'smg403':(smgname,116475,'Single IP stack and global registers',[('S"Hello"@.0.','Hello'),('S67*:0.','42'),('S4Zz2+:0.','6'),('S(65).0.','A')]),
'dewey03':('Dewey',159922,'Classification codes and multiline expressions',[('011.123 123','abc123'),('900.006\n010.000\n700.000\n250.006\n501.000\n250.007\n800.000','42'),('000.660 B99','660B99')])}
labels={k:[n,m+' / '+('WASI C' if k in ('smg403','topline03') else 'CPython WASI')] for k,(n,r,m,t) in spec.items()}
def register(reg):
 from urllib.parse import quote
 for k,(name,rev,desc,cases) in spec.items():
  vm='spr52003a' if k in ('smg403','topline03') else 'python'
  reg(k,vm,[k] if vm!='python' else ['-B','/tools/spr52003a.py',k],cases,'esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(rev))
