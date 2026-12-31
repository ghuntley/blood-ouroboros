from collections import Counter
import json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
plans=[(22,'yaarlang',['summatciin26'],'boltlang'),(22,'lahlang',['bbij26'],'yorlang'),(12,'naide',['chops26'],'ahead'),(22,'boltlang',['why26'],'lim')]
from collections import Counter
abc='0123456789abcdefX'
D='__INSERT_TABLE__'
def namespace(v,f='0x0'):
 return '{(let #THIS#\\o:'+v+'&#63;&#63;let #THIS#\\f:'+f+'&#63;&#63;)}'
def table(counts):
 ordered=abc+''.join(c for c,_ in counts.most_common() if c not in abc)
 names={c:chr(97+i) if i<25 else 'C_'+hex(ord(c)) for i,c in enumerate(ordered)}
 head=''.join('let '+name+':'+namespace(hex(ord(c)))+'??' for c,name in names.items())
 return head,{c:'let z:#OUT#+'+name+'??' for c,name in names.items()}
def make(raw):
 counts=Counter(raw.replace(D,'')+abc)
 head,codes=table(counts)
 keys='ABDEFGHIJKLMNPQRSVWY'
 pool=iter(pre+k for pre in ('',',',';','!','-','~','|') for k in keys)
 mapping={c:next(pool) for c,_ in counts.most_common()}
 src=D.join(x.translate(str.maketrans(mapping)) for x in raw.split(D))
 rules=[(c,mapping[c]) for c in abc]+[(mapping[c],codes[c]) for c in sorted(counts,key=lambda c:(-len(mapping[c]),counts[c]))]
 expr="'"+src+"'"
 prefix=''
 for i,(a,b) in enumerate(rules):
  if i and i%10==0:
   prefix+='maan lo variable'+str(i)+' = '+expr+' '
   expr='variable'+str(i)
  expr="jodo(todo("+expr+",'"+a+"'),'"+b+"')"
 return "shuru karte hai "+prefix+"chillao '"+head.replace('\\','\\\\')+"'+"+expr+" khatam tata bye bye\n"

def setup(k,counts):
 if k=='summatciin26':
  head,codes=table(counts)
  return head,'',codes
 if k=='bbij26':return '','0 0 -1* -1',{c:f'{ord(c)}* -1 0 -1 ' for c in counts}
 if k=='chops26':return '','',{c:'\nc`'+c+' ' for c in counts}
 raise ValueError(k)
class Source(str):pass
def generate(k,s):
 if k=='why26':
  return '"'+s.replace('"','"`34,"').replace('\n','"`10,"')+'"`B\n'
 counts=Counter(s.replace(D,'')+abc)
 head,tail,codes=setup(k,counts)
 val=D.join(t.translate(str.maketrans(codes)) for t in s.split(D))
 o=Source(head+val+tail+'\n')
 o.raw=s;o.head=head;o.tail=tail;o.codes=codes
 return o
def field(s,k):
 if k=='why26':return s
 _,_,mapping=setup(k,Counter(abc))
 return s.translate(str.maketrans(mapping))
def host(p,n):
 if n=='yaarlang':return make(p.raw)
 counts=Counter(p.raw.replace(D,'')+abc)
 avoid=set(abc+''.join(p.codes.values()))
 keys=[c for c in 'ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPRSTUWY' if c not in avoid]
 if n=='naide':
  assert p.raw.endswith('\n')
  return 'log '+json.dumps(p.raw[:-1])+".replaceAll('',String.fromCharCode(32,10,99,96)).slice(1,-3)+String.fromCharCode(10,99,96,10,32)\n"
 else:
  codes=dict(zip([c for c,v in counts.most_common()],keys+[a+c for a in ',:!' for c in keys]))
  pairs=[(c,codes[c]) for c in abc]+[(codes[c],p.codes[c]) for c in sorted(counts,key=lambda c:(-len(codes[c]),counts[c]))]
 assert len(codes)==len(counts)
 src=D.join(t.translate(str.maketrans(codes)) for t in p.raw.split(D))
 js=json.dumps(src)+''.join('.replaceAll('+json.dumps(a)+','+json.dumps(b)+')' for a,b in pairs)
 if n=='lahlang':return 'eh listen lah oi '+js+'+'+json.dumps(p.tail)+'; ok lah bye\n'
 raise ValueError(n)
wrap={ks[0]:lambda s,k=ks[0]:generate(k,s) for _,n,ks,t in plans}
hosts={n:lambda p,n=n:host(p,n) for _,n,ks,t in plans if n!='boltlang'}
labels={}
records={
 'summatciin26':('Summatciin',124132,'Global and namespace declarations, integer addition, #OUT# character and number modes',[
 ('let a:0x40??let z:#OUT#+'+namespace('a+0x1')+'??','A'),
 ('let e:0x20+0xa??let y:'+namespace('e','0x1')+'??let z:#OUT#+y??','42'),
 ("let k:0x47+'0x5??let d:#OUT#+"+namespace('k')+'??','B')],'let x:bad+0x1??'),
 'why26':('Y',92740,'Fischbacher Y stack integers, strings, arithmetic, blocks, J conditionals, string and character output',[
 ('6 7*.','42'),('3 2<["A"`]["B"`]J','B'),('[60 5+,]!','A'),('"Hi"`10,B','Hi\n')],'1+'),
 'bbij26':('ByteByteIfJump',205855,'Byte subtraction, equality branches, immediate and addressed operands, character output and halt',[
 ('72* -1 -1* 5 105* -1 -1* -1','Hi'),('2* 9 65 5 9 -1 -1* -1 67','A'),
 ('1* 13 66 9 67* -1 -1* -1 13 -1 -1* -1 67','B')],'2 -1 -1* 0'),
 'chops26':('Chops',167896,'Relative opcodes, typed character and numeric stacks, arithmetic and output',[
 ('\nc`H ','H'),('\nABZ\x16','90'),('\nABAB\x16','66')],'\nc`')}
labels={k:[n,d+" subset / CPython WASI"] for k,(n,r,d,cases,failure) in records.items()}
tests={k:v[3] for k,v in records.items()}
bad={k:v[4] for k,v in records.items()}
def register(reg):
 from urllib.parse import quote
 for k,(name,rev,desc,cases,failure) in records.items():
  reg(k,'python',['-B','/tools/sky58026a.py',k],cases,'esolangs.org/w/index.php?title='+quote(name)+'&oldid='+str(rev))
