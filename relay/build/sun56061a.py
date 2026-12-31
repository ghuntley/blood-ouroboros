from urllib.parse import quote
import json,string,collections
D='__INSERT_TABLE__';A='0123456789abcdefX'
info={
'gnome61':('GnomeLang',178442,'Garden headers, single gnome movement and writes'),
'ten61':('0123456789.',161136,'Main packet cell arithmetic and alternate accumulator')}
labels={k:[n,desc+' / C WASI'] for k,(n,v,desc) in info.items()}
tests={
'gnome61':[('[13:0[1,0,1,0,0,0,0,0,1]]','A'),('[(13,2) 13:1[0,0,0,0,0,0,1,0]] 13v1 13>>0 13v1 !','B'),('[(13,0) 13:1[0,1,0,0,0,0,1,0]] 13>8 13v1 13>>0 13v1 !','C')],
'ten61':[('33353.35','30'),('!2\n.333.3331336','!\\x02'.encode().decode('unicode_escape')),('.111215','3')]}
bad=dict(gnome61='[13:0[1,0,2]]',ten61='!1\n13')
def register(reg):
 for k,(n,v,_) in info.items():
  reg(k,'sun56061a',[k],tests[k],'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(v))
wrap={}
prior={}
class Source(str):pass
def ten(n):
 t=(n+5)//10
 return '.'+'3'*t+'.'+('3' if n>=10*t else '4')*abs(n-10*t)+'69'
def gnome(n):return ''.join(','+c for c in format(n,'08b'))
units=dict(ten61=ten,gnome61=gnome)
def dyn(d,k):return d.translate({n:units[k](n) for n in map(ord,set(d))})
def program(s,k):
 assert s.isascii()
 begin={'gnome61':'[13:0[1','ten61':'!1\n'}[k]
 end={'gnome61':']]\n','ten61':'\n'}[k]
 z=Source(begin+D.join(dyn(t,k) for t in s.split(D))+end)
 z.raw=s;z.k=k;z.begin=begin;z.end=end;return z
def pack(s):
 x=s.raw;k=s.k;u=units[k]
 freq=collections.Counter(x.replace(D,'')+A)
 exclude=A+''.join(u(n) for n in map(ord,freq))
 pool=''.join(c for c in string.ascii_letters+'!@$%&*?_-~' if c not in exclude)
 singles=pool[:-6]
 keys=list(singles)+[a+b for a in pool[-6:] for b in singles]
 mp=dict(zip([c for c,v in freq.most_common()],keys))
 body=D.join(t.translate(str.maketrans(mp)) for t in x.split(D))
 rules=[(c,mp[c]) for c in A]+[(v,u(ord(c))) for c,v in sorted(mp.items(),key=lambda i:-len(i[1]))]
 return body,rules
def encode(s,k):
 q=json.dumps
 if k=='thinbasic':
  body,rules=pack(s)
  return 'Uses "Console"\nString t = '+q(body)+'\n'+''.join('t = Replace$(t,'+q(a)+','+q(b)+')\n' for a,b in rules)+'Console_Write("!1"+Chr$(10)+t+Chr$(10))\n'
 if k=='jasper':
  x=s.raw
  import re
  tokens=collections.Counter(re.findall(r'#[+#:]+[.]',x))
  codes=[c for c in string.ascii_letters+string.punctuation if c not in x+A+'!?FGJKQW/|YZ'+'\\"']
  fragments=dict(zip(codes,[f for f,n in tokens.most_common() if n>2]))
  for c,f in fragments.items():x=x.replace(f,c)
  def sub(mp,x):
   return '(join (map (fn (v) (if '+''.join('(is v '+q(c)+') '+q(f)+' ' for c,f in mp.items())+'v)) '+x+') "")'
  raw=sub(fragments,q(x))
  bits=sub({c:gnome(ord(c)) for c in sorted(set(s.raw.replace(D,'')+A))},raw)
  return '(prn (str '+q(s.begin)+' '+bits+' '+q(s.end[:-1])+'))\n'
 raise ValueError(k)
chains={15:['thinbasic ten61 hindil','jasper gnome61 golsp']}
for seqs in chains.values():
 for seq in seqs:
  a,b,c=seq.split()
  prior[a]=lambda s,a=a:encode(s,a)
  wrap[b]=lambda s,b=b:program(s,b)
checks={'thinbasic':('Uses "Console"\nConsole_Write(Replace$("abba","b","ee"))','aeeeea'),'jasper':('(prn (join (map (fn (v) (if (is v "x") "up" v)) "xax") ""))','upaup\n')}
