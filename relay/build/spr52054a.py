import json,string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
keys=string.ascii_lowercase[:17]
def timers54(t):
 return "(['"+t.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"']~)-(^,~)"
def dig54(t):return 'NOP\nOUT '+json.dumps(t)+'\nHLT\nQUI'
def pts54(t):
 return ('[ORG 0]\nPUSHI8 2\nPUSHI32 0xFF000001\nMAPDEV\nPUSHI24 source\nPUSHI24 finish\nSUB\nPUSHI24 source\nPUSHI32 0x02000000\nCOPY\nsource: DB '+json.dumps(t)+'\nfinish:')
class Layer(str):pass
def snakepart(t):
 return t.translate({i:'\n#'+{10:'\\n',9:'\\t',92:'\\\\'}.get(i,chr(i)) for i in range(128)})
def snake54(t):
 s=Layer('$v'+D.join(map(snakepart,t.split(D))))
 s.target=t
 return s
def chpart(t):return t.translate({i:('C110 T' if i==10 else 'c1'+chr(i)+'T') for i in range(128)})
def chan54(t):
 s=Layer('cc.'+D.join(map(chpart,t.split(D)))+'X')
 s.target=t.target
 return s
def code(x):return chpart(snakepart(x))
def bits(c):return ' '.join(format(ord(c),'08b')[::-1])
def byt54(s):
 vocab=dict(zip(alpha,keys))
 q=iter(list(string.ascii_lowercase[17:]+string.ascii_uppercase+string.digits[2:])+[u+n for u in 'abcd' for n in string.digits])
 def tokens(t):
  z=[]
  for c in t:
   if c not in vocab:vocab[c]=next(q)
   z.append(vocab[c])
  return z
 a,b=map(tokens,s.target.split(D))
 left='main = headerEnd '+' '.join(b[::-1])+' '
 right=' '.join(a[::-1])+' headerStart print\nprint = print 0\n'
 def emit(name,body):return name+' = '+' '.join('z'+str(ord(c)) for c in body[::-1])+'\n'
 right+=emit('headerEnd','X')+emit('headerStart','cc.'+chpart('$v'))
 right+=''.join(emit(k,code(t)) for t,k in vocab.items())
 right+=''.join('z'+str(ord(c))+' = '+bits(c)+'\n' for c in sorted(set(s.replace(D,'')+code(alpha)+chr(39))))
 return left+D+right
def pair54(s):
 a,b=s.split(D)
 names=dict(zip(keys+' ',string.ascii_uppercase))
 spare=iter(list(string.ascii_lowercase+string.ascii_uppercase[len(names):])+[c+v for c in 'UVW' for v in string.ascii_lowercase])
 for c in sorted(set(a+b)):
  if c not in names:names[c]=next(spare)
 defs=''.join(k+'='+','.join(format(ord(c),'08b')[::-1])+',;' for c,k in names.items())
 def output(t):return 'output '+''.join(names[x]+',' for x in t)+';'
 return defs+'rev ppp {ppp?{rev >ppp;output <ppp,;}}'+output(a)+'rev '+D+';'+output(b)
def table(d,k):
 if k=='pair54':return d.translate({ord(c):'R,'+a+',' for c,a in zip(alpha,string.ascii_uppercase)})
 if k=='byt54':return d[::-1].translate({ord(c):a+' ' for c,a in zip(alpha,keys)})
 if k=='chan54':return d.translate({ord(c):code(c) for c in alpha})
 if k=='snake54':return d.translate({ord(c):snakepart(c) for c in alpha})
 return d
def rpp(s):
 l,r=s.split(D)
 assert "'" not in s
 body="'"+D+"'"
 for c in alpha:body="'"+c+"&"+table(c,'pair54')+"'/("+body+")"
 return "print '"+l+"'+("+body+")+'"+r+"':"
wrap={f.__name__:f for f in (pair54,byt54,chan54,snake54,pts54,dig54,timers54)}
def ptsprog(stmt):
 return 'PUSHI8 2\nPUSHI32 0xFF000001\nMAPDEV\n'+stmt+'\nPUSHI24 str\nPUSHI32 0x02000000\nCOPY\nstr: DB "ABCDE"'
def byteprogram(seq):
 return 'main = '+seq+' print\nprint = print 0\na = '+bits('A')+'\nb = '+bits('B')+'\nab = b a\n'
data={
 'timers54':('Timers',122894,'Single-scope terminating timers and shared arithmetic stack',[(timers54("a'b"),"a'b"),("7(^:^+*.~)",'98'),('([65|66]~)-(^,~)','AB'),('([2][3]~)-(^^+.~)','64')],'0($)'),
 'dig54':('10 digits, 100 digytes',185366,'Symbolic variables, arithmetic, stack and OUT',[('DEF a, INT, 6\nDEF b, INT, 7\nOUT a * b','42'),('DEF x, INT\nPUSH 68\nPOP x\nDEC x\nOUT x','67'),('CNS q, INT, 8\nOUT q + 1\nHLT\nOUT 0','9')],'DEF x, INT\nPOP x'),
 'pts54':('PTSL',133724,'PTSLASM terminal mapping, integer stack and data copy',[(ptsprog('PUSHI8 2\nDUP\nADD'),'ABCD'),(ptsprog('PUSHI8 2\nPUSHI8 5\nSUB'),'ABC'),(ptsprog('PUSHI8 3\nPUSHI8 1\nAND'),'A')],'PUSHI8 256'),
 'snake54':('Snake Shit',123433,'Snake direction, length, variables and character output',[('$v\n=12\n-4\n*','8'),('$v\n=6\n@a\n=2\n%a\n*','6'),('$v\n=0\n~*\n+4\n~*','4'),('$>#H#i','Hi')],'$v\n#'),
 'chan54':('Channeler',123014,'Register channels, memory, arithmetic and ASCII transmission',[('C16 C27 cc*Tcc:T','42'),('cc.c1HTc1iT','Hi'),('C19 M1C14 m2cc+Tcc:T','13')],'bad'),
 'byt54':('ByT',112335,'Stack declarations, execution, folding and recursive output',[(byteprogram('b a'),'AB'),(byteprogram('ab a b'),'BAAB'),('main = a 0 0 0 0 0 0 0 0 print\nprint = print 0\na = '+bits('Q'),'')],'main = missing'),
 'pair54':('Pairpointing',170335,'Nested binary pairs, selectors and unary recursive functions',[('x=0,1,0,1,;output_num x;','10'),('a=1,0,0,0,0,0,1,;b=0,1,0,0,0,0,1,;rev p{p?{rev >p;output <p,;}}rev a,b,;','BA'),('a=1,1,0,1,;output_num >a;','5')],'output missing;')}
labels={n:[a,d+' subset / CPython WASI'] for n,(a,r,d,t,b) in data.items()}
def register(reg):
 for n,(a,r,d,t,b) in data.items():
  reg(n,'python',['-B','/tools/spr52054a/'+n+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r))

# RPP packs the static Pair program and expands the dynamic payload through SStack.
import ivy50656a as stack
def stacked(d):
 return stack.dyn(table(d,'pair54'),'sstack56')
def via_stack(x):
 body,rules=stack.pack(x)
 # Static source uses private symbols, so the first 17 replacements see table bytes only.
 mapping=dict(rules[:len(alpha)])
 for c in 'R,':
  # Decode the private symbols used for static R and comma.
  mapping[c]=next(sym for sym,out in rules[len(alpha):] if out==stack.unit(ord(c),'sstack56'))
 # The payload needs all output names, even if absent in the static prefix.
 for c in string.ascii_uppercase[:17]:
  mapping[c]=next(sym for sym,out in rules[len(alpha):] if out==stack.unit(ord(c),'sstack56'))
 first=[(c,''.join(mapping[t] for t in table(c,'pair54'))) for c in alpha]
 text="'"+body+"'"
 for a,b in first+rules[len(alpha):]:text="('"+a+"&"+b+"'/"+text+")"
 return 'print '+text+':'
