import json,string,re
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
keys='abcdefghijklmnopq'
upper=keys.upper()
def bits(s):return ''.join(format(c,'08b') for c in s.encode())
def macro(name,s):
 b=bits(s)
 return '`='+name+'[x.'+'`'*len(b)+b+'x]'
def alpl54(s):
 tokens=dict(zip([x+' ' for x in keys],upper))
 def tokenize(u):return re.findall(r'celpack |Celpack\.clpk; |Celpack::IO:: |\("|"\);|[A-Za-z] |\.\. |.',u)
 a,b=map(tokenize,s.split(D))
 spare=iter('abcdefghijklmnopqrstuvwyzRSTUVW23456789Y!%;:+-,_')
 for t in a+b:
  if t not in tokens:tokens[t]=next(spare)
 def code(seq):return ''.join('`'+tokens[t]+'Z' for t in seq)
 return '`=Z[x.x]'+''.join(macro(k,t) for t,k in tokens.items())+code(a)+D+code(b)
def tgout(s):return ''.join(('nc' if c.isdigit() else 'oc')+c for c in s)
def textg54(s):
 a,b=s.split(D);j=a.index('x]')+2
 while a[j:j+2]=='`=':j=a.index('x]',j)+2
 defs=a[:j]
 data=a[j:]+D+b
 alphabet=sorted(set(a[j:]+b)-{'Z','`'}|set(upper))
 h=''.join('f'+k+tgout('`'+k+'Z')+'e' for k in alphabet)
 def encode(t):
  assert len(t)%3==0
  return ''.join('r'+c for c in t[1::3])
 return 'mwcasc1'+(h+tgout(defs)).replace('oc'+chr(96),'ow')+D.join(encode(t) for t in data.split(D))
def leoenc(s):return ''.join("'"+t+'.' for t in s)
def leocode54(s):return '→'+D.join(map(leoenc,s.split(D)))
def moenc(s):
 assert '"' not in s
 return '"'+s+'"$'+'.'*len(s)
def mob54(s):
 assert s.startswith('→')
 return '/2192/.'+D.join(map(moenc,s[1:].split(D)))
def xproc(s):
 from spire48606d import pipeline
 a,b=s.split(D)
 def tg(t):
  v=t.split('"')[1]
  assert leoenc(v[1::3])==v
  return v[1::3]
 l,r=tg(a),tg(b)
 assert not any(c in l+r for c in '"\'&<>')
 p='replace(translate(.,"'+alpha+'","'+upper+'"),"(.)","r$1")'
 def quoted(t):
  if '"' not in t:return '"'+t+'"'
  assert "'" not in t
  return "'"+t+"'"
 def literal(t):
  count=3*len(t)
  a,b=divmod(count,192)
  dots='concat(replace("'+'.'*a+'","(.)","'+'.'*192+'"),"'+'.'*b+'")'
  # Compress a terminal sequence of function calls in the XPath literal.
  n=len(t)
  while n>=2 and t[n-2]=='r':n-=2
  calls='concat("'+t[:n]+'",replace("'+t[n+1::2]+'","(.)","r$1"))'
  return 'concat('+quoted('"')+',replace('+calls+',"(.)","\'$1."),'+quoted('"$')+','+dots+')'
 expr='concat("/2192/.",'+literal(l)+','+quoted('"')+',replace('+p+',"(.)","\'$1."),'+quoted('"$')+',replace(.,"(.)","......"),'+literal(r)+')'
 # Repeated left/right data is static; the dynamic table only occurs in p:inline.
 return pipeline(D,expr.replace("'",'&apos;').replace('"','&quot;'))+'\n'
def unlabels54(s):return 'celpack Celpack.clpk; Celpack::IO:: ('+json.dumps(s,ensure_ascii=False)+');'
def barenc(s):
 f={ord(c):chr(ord(c)+17)+'\n' for c in '0123456789'}
 f.update({86:'K\n',118:'L\n',10:'M\n'})
 return s.translate(f)
def header():
 code='|z\n    .\n    .\n'
 for c in '0123456789Vv\n':
  bits=bin(ord(c))[2:]
  code+='|'+barenc(c)[0]+'\n'+''.join('    '+('z'*i or '.')+'\n' for i,v in enumerate(bits[::-1]) if v=='1')
 return code
class Bar(str):pass
def barx54(s):
 item=Bar(header()+D.join(barenc(t) for t in s.split(D)))
 item.original=s.original
 return item
def kv(s):
 import arc49759a
 x=arc49759a.kv(s)
 old="str(ord(c)) + chr(10) + 'Vv' + chr(10)"
 assert x.count(old)==1
 # A printable modular encoding keeps the embedded header free of escapes.
 h=''.join(chr((ord(c)+41)%125) for c in header())
 assert not set(h)&set("'\\\"")
 return x.replace('text: ',"text: ''.join(chr((ord(h)-41)%125) for h in '"+h+"') + ").replace(old,"''.join(chr(ord(d)+17) + chr(10) for d in str(ord(c))) + 'M' + chr(10) + 'K' + chr(10) + 'L' + chr(10) + 'M' + chr(10)")
def table(d,n):
 if n=='barx54':
  import arc49759a
  return barenc(arc49759a.bcode(d))
 if n=='unlabels54':return d.translate({ord(c):k+' ' for c,k in zip(alpha,keys)})
 if n=='alpl54':return d.translate({ord(c):'`'+k+'Z' for c,k in zip(alpha,upper)})
 if n=='textg54':return d.translate({ord(c):'r'+k for c,k in zip(alpha,upper)})
 if n in ('mob54','leocode54'):
  v=d.translate({ord(c):leoenc('r'+k) for c,k in zip(alpha,upper)})
  return moenc(v) if n=='mob54' else v
 return d
wrap={f.__name__:f for f in (barx54,mob54,leocode54,textg54,alpl54,unlabels54)}
def loop(a,b):
 return 'celpack Celpack.clpk; int () { int mut = '+str(a)+'; while ( '+('<' if a<b else '>')+' '+str(b)+') { '+('++' if a<b else '--')+'; } return ; } Celpack::IO:: ();'
data={
'barx54':('BAR-X',196642,'Sum-of-products definitions, roots and tests',[('|a\n    .\n    .\n|b\n    aaaaaa\n    .\nb\n','A'),('|a\n    .\n    .\n|b\n    aaaaaa\n    a\n|ab\n    aaaaaaa\n    aa\n|a\n    c\n'.replace('|ab','|c\n    aaaaaa\n    aa\n|ab'),'D'),('|a\n    .\n    .\n|bc\n    aaaaaaaaaaaa\nb\n','@')],'|a\n'),
'mob54':('Möbius',79832,'Deque strings, repetition, reversal and Unicode',[('/40/+.','A'),('/3//41/#...','AAA'),('"abc"%...','cba')],'$'),
'leocode54':('Leocode',155074,'Eastbound single player, tape and stack',[('→67*#','42'),('→3A3*G3P#','30'),('→"abc"r...','abc')],'→#'),
'textg54':('TextGarbage',86666,'Variables, functions, comparisons and integer arithmetic',[('mac7mc6na','42'),('faocHocierara','HiHi'),('vac3cac'.replace('cac','cagc2ocYe'),'Y')],'oz'),
'alpl54':('ALPL',103790,'Unary lambda application and bit output',[(macro('A','A')+'`A[x.x]','A'),('`=Z[x.x]'+macro('B','B')+'``BBZ','BB'),('`[p.`p[x.x]]'+macro('H','Hi')[3:],'Hi')],'`1[x.x]'),
'unlabels54':('Unlabels',113298,'Anonymous integer loops and Celpack I/O',[(loop(3,12),'12'),(loop(8,2),'2'),(unlabels54('hello'),'hello')],'celpack Celpack.clpk; Celpack::IO:: ();')}
labels={n:[a,d+' subset / CPython WASI'] for n,(a,r,d,t,b) in data.items()}
def register(reg):
 for n,(a,r,d,t,b) in data.items():
  reg(n,'python',['-B','/tools/ivy50654a/'+n+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r))
