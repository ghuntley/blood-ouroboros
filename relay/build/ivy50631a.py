import json,re
D='__INSERT_TABLE__'
q=json.dumps
letters='0123456789abcdefX'
tmp='GHIJKLMNOPQRSTUVW'
def prep(s):
 assert s.endswith('\n') and s.count('\n')==1
 return 'ENABLED=1\nPROGRAM='+s+'if ENABLED == 1\nPROGRAM\nend\n'
def korean(s):return '출력 '+q(s)+'\n'
def split(s,f):return D.join(map(f,s.split(D)))
def chars(f):return {c:f(c) for c in range(1,128)}
num=chars(lambda n:'%03d '%n)
def numl(s):
 assert s.isascii()
 return '1\n10 4 '+split(s,lambda x:x.translate(num))+'\n0\n'
positive='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.:!<[({/|"=+^&@$'
negative="          abcdefghijklmnopqrstuvwxyz,;?>])}\\_'~-"+chr(96)+'*#%'
def digit(i):
 a=str(abs(i));return a+('_' if len(a)>1 else '')+('~' if i<0 else '')+'('
code={ord(c):digit(i) for i,c in enumerate(positive)}
code.update({ord(c):digit(-i) for i,c in enumerate(negative) if i>=10})
code.update({32:'4~(',10:'2~(',9:'3~('})
def eoo(s):
 assert set(map(ord,s))<=code.keys(),set(map(ord,s))-code.keys()
 return ',{,{'+split(s,lambda x:x.translate(code))+'},}\n'
def literal(s):return "p"+"p".join(s) if s else ""
def bite(s):
 assert 'b' not in s
 return split(s,literal)
def knots(s):return ''.join(('\\n' if c=='\n' else "'"+c)+'\n' for c in s)
def quip(s):return split(s,knots)+'/\\\n'
wrap=dict(korean31=korean,prep31=prep,numl31=numl,eoo31=eoo,bite31=bite,quip31=quip)
dynamic={'numl31','eoo31','bite31','quip31'}
def table(d,n):
 if n=='numl31':return d.translate(num)
 if n=='eoo31':return d.translate(num).translate(code)
 if n=='quip31':
  import arc49726a
  return d.translate(str.maketrans({c:knots(arc49726a.pm(c)) for c in letters}))
 if n=='bite31':
  return d.translate(str.maketrans({c:literal(table(c,'eoo31')) for c in letters}))
def make(s):
 from collections import Counter
 assert s.startswith('p,p{p,p{') and s.endswith('p}p,p}p\n')
 left,right=s[8:-8].split(D)
 rows=list(zip(letters,tmp))+[(m,table(c,'bite31').replace('(','@')) for c,m in zip(letters,tmp)]
 cmds=['l := (','x := '+D]
 for c,v in rows:cmds.append('x := $(subst '+c+','+v+',$(x))')
 for key,t in [('a',left),('b',right)]:
  t=t.replace('(','@')
  counts=Counter(re.findall(r'(?:p[0-9]p@){3}p4p~p@',t))
  lut=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnoqrstuvwxyz',[word for word,n in counts.most_common() if n>50]))
  for c,w in lut.items():t=t.replace(w,c)
  cmds.append(key+' := '+t)
  for c,w in lut.items():cmds.append(key+' := $(subst '+c+','+w+',$('+key+'))')
 cmds+=['$(info p,p{p,p{$(subst @,$l,$a$x$b)p}p,p}p)','.PHONY: all','all: ;']
 return '\n'.join(cmds)+'\n'
def sleep(s):
 import arc49726a
 a,b=s[:-3].split(D)
 chars='put(0123456789)\n'
 def pack(s):
  for c in chars:s=s.replace(knots(c),c if c!='\n' else '|')
  assert not set(s)-set('put(0123456789)|')
  return s
 cmd='$x="'+D+'"; '
 for c,v in list(zip(letters,tmp))+[(m,arc49726a.pm(c).replace('\n','|')) for c,m in zip(letters,tmp)]:
  cmd+='$x=strrep($x,"'+c+'",'+q(v)+'); '
 cmd+='$x='+q(pack(a))+' . $x . '+q(pack(b))+'; '
 for c in chars[:-1]:cmd+='$x=strrep($x,"'+c+'",chr(39) . "'+c+'" . chr(10)); '
 return cmd+'print(strrep($x,"|",chr(92) . "n" . chr(10)) . "/" . chr(92) . chr(10));\n'
drivers=dict(sleep26=sleep,gnumake=make)
tests={
'korean31':[('x 를 정의하고 7 으로 설정합니다.\nx 를 x 곱하기 6 으로 설정합니다\n출력 x','42'),('출력 11 뺄 3','8'),(korean('song'),'song')],
'prep31':[('x=7\nx=x*6\nx','42\n'),('x=0\nif x >= 1\nx\nend\ny=3\ny','3\n'),(prep('result\n'),'result\n')],
'numl31':[(numl('Ok'),'Ok'),('1000 1 1000 3 23\n1\n10 1000 1 1000\n0','23'),('2000 1 2000 3 77\n2000 1 2000 4 067 097 116\n1\n10 2000 1 2000\n0','77 Cat')]}
negative={'korean31':'출력 xx','prep31':'if 1 == 1\nx=2','numl31':'1\n10 4 999\n0'}
def method(s):return ',{,{'+s+'},}'
tests.update(eoo31=[(method('67*('),positive[42]),(method('55=('),'1'),(method('49-('),'5'),(eoo('Hello!'),'Hello!')],bite31=[('qa2','c'),('aZpbp1','Z1'),('pLqp3','Ls')],quip31=[('6&\n;;\n7&\n**\n/\\','42'),('1@\n2&\n##\n++\n/\\','24'),(quip('A\nB'),'A\nB')])
negative.update(eoo31=method('('),bite31='qz',quip31='??')
names={
 'korean31':('한국어','Korean assignment, arithmetic and console output',127425),
 'prep31':('Preprocessor','Object macros and conditional expansion',57215),
 'numl31':('Numberlang','ASCII triples, numbers, groups and variable references',83711),
 'eoo31':('EOOOL','Single-class numeric stack and signed character encoding',34506),
 'bite31':('Bite bytes','Character shifts, print, variable store and guarded jumps',158220),
 'quip31':('Quipu','Single thread, typed knots and arithmetic',93350)}
labels={k:[n,v+' subset / CPython WASI'] for k,(n,v,r) in names.items()}
def register(reg):
 from urllib.parse import quote
 for k,(n,v,r) in names.items():reg(k,'python',['-B','/tools/ivy50631a/main.py',k],tests[k],'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(r))
