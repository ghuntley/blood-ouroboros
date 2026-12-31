# SPDX-License-Identifier: 0BSD
import json,string,functools
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Frame(str):pass
def make(s,key,l,fn,r):
 raw=getattr(s,'raw',s)
 assert raw.isascii()
 lut={ord(c):fn(c) for c in sorted(set(raw.replace(D,'')+abc))}
 p=Frame(l+D.join(x.translate(lut) for x in raw.split(D))+r)
 p.raw=raw;p.key=key;p.l=l;p.lut=lut;p.r=r
 return p
def jsbase(i,n):
 a='!'*i+'('
 return a+a+'!+'*n+'!![]))'
jhead='+'.join(jsbase(i,n) for i,n in enumerate((48,97,88)))
def js(c):
 if c not in abc:return '+([])[([])['+'!+'*ord(c)+'([])+([])]]()'
 i=0 if c.isdigit() else 2 if c=='X' else 1
 n=ord(c)-(48,97,88)[i]
 x='!'*i+'('+'!'*i+'[])'
 return '+'+x+'['+'!+'*n+x+']()'
def jsf(s):return make(s,'jsf58044',jhead,js,'')
def name(c):return 'n'+(string.ascii_letters[abc.index(c)] if c in abc else 'x'+str(ord(c)))
def fire(c):return 'Fire '+name(c)+'\n'
def binodu(z):
 def node(n):return 'Node '+n+'\nCompare\nAction\n'
 def emit(t):
  text=''.join('Fire b'+str(ord(c))+'\n' for c in t)
  pair='Fire b43\nFire b33\n'
  for j in range(6,-1,-1):text=text.replace(pair*(1<<j),'Fire plus'+str(j)+'\n')
  return text
 pre='Automatic '+node('run')+emit(z.l)
 end='Stop\n'+node('plus0')+'Fire b43\nFire b33\n'
 for j in range(1,7):end+=node('plus'+str(j))+('Fire plus'+str(j-1)+'\n')*2
 for c in sorted(set(z.l+''.join(z.lut.values()))):
  end+=node('b'+str(ord(c)))+''.join('Output '+str(bit=='1')+'\n' for bit in format(ord(c),'08b'))
 for i,s in z.lut.items():end+=node(name(chr(i)))+emit(s)
 return make(z,'bin58044',pre,fire,end)
def sym(c):
 if '!'<=c<='~' and c!='_':return "'0"+c
 a,b=divmod(ord(c),9)
 prefix='*9'+str(min(a,9))+'#'
 if a>9:prefix+='*9'+str(a-9)+'$+#$#'
 return prefix+'+#'+str(b)+"#'1#"
def symball(s):return make(s,'sym58044','',sym,'')
digits='0123456789ABCDEFGHIJ'
def base20(n):return digits[n//20]+digits[n%20]
def load(c,reg):return 'MOV R%d, #%s\n'%(reg,base20(ord(c)))
def wrt(c):
 return ('' if c in abc+"'" else load(c,19))+'WRT R%d\n'%((abc+"'").index(c)+1 if c in abc+"'" else 19)
def vig(c):return ''.join(map(wrt,sym(c)))
def vigesimal(z):
 l='.text\n'+''.join(load(c,i+1) for i,c in enumerate(abc+"'"))
 return make(z,'vig58044',l,vig,'HLT\n')
def chord(c):
 high=ord(c)>75
 n=ord(c)-(100 if high else 52)
 note='G' if high else 'C'
 a=note+' ';b=note+'m '
 return (a*n+b*(-n) if n else a+b)+'X '+a*(-n)+b*n+('C Cm ' if high else '')
chead='C '*52+'G '*100+'C Cm '
def cholc(s):return make(s,'chord58044',chead,chord,'')
wrap=dict(bin58044=binodu,jsf58044=jsf,vig58044=vigesimal,sym58044=symball,chord58044=cholc)
fns=dict(jsf58044=js,bin58044=fire,vig58044=vig,sym58044=sym,chord58044=chord)
def table(d,k):return d.translate({ord(c):fns[k](c) for c in abc})
def cursed(p):
 from atlas23a import program
 def show(t):return 'vibez.spill_no_newline('+json.dumps(t)+')'
 code='sus s tea = '+json.dumps(p.raw)+'\n'+show(p.l)+'\nbestie i := 0; i < len(s); i++ {\n'
 code+='sus n normie = runtime_char_to_ascii(runtime_string_char_at(s, i))\n'
 for i,t in p.lut.items():code+='ready n == %d { '%i+show(t)+' }\n'
 return program(code+'}\n'+show(p.r))
def yak(p):
 s='import libs.strings\ndef main() -> int:\n    v: str = '+json.dumps(p.raw)+'\n    i = 0\n    print('+json.dumps(p.l)+')\n    while i < len(v):\n        n = strings.get(v, i)\n'
 for i,t in p.lut.items():s+='        if n == %d:\n            print(%s)\n'%(i,json.dumps(t))
 return s+'        i = i + 1\n    return 0\n'
def oper(p):
 # Use a disjoint interim alphabet before inserting Fire statements.
 clean='ABCDEGHIJKLMNOPQR'
 codes='TUVWYZghijklmnop'
 vals={i:(clean[abc.index(chr(i))] if chr(i) in abc else 'y'+codes[i//16]+codes[i%16]) for i in p.lut}
 v=json.dumps(D.join(t.translate(vals) for t in p.raw.split(D)))
 pairs=[(c,vals[ord(c)]) for c in abc]
 pairs+=[(a,p.lut[i]) for i,a in sorted(vals.items(),key=lambda x:len(x[1]),reverse=True)]
 # Fire emits letters and node names, quote those through placeholders.
 for a,b in pairs:
  v+=' => string:replaceAll('+json.dumps(a)+','+json.dumps(b)+')'
 return 'Select: '+json.dumps(p.l)+' + ('+v+') + '+json.dumps(p.r)
prior=dict(yaksha=yak,cursed=cursed,operon506=oper)
def upstream_args(k):return ['-B','/tools/sky58044a/'+k+'.py']

labels={
 'jsf58044':['JSFlak','Three stacks, additive and postfix expressions, character output and loops / CPython WASI'],
 'bin58044':['Binodu','Boolean nodes with compare/action, synchronous firing and bitwise output / CPython WASI'],
 'vig58044':['8 icosigits, 200 icosigytes','Vigintenary assembler with 20 registers, branches and VCP-400 ASCII output / CPython WASI'],
 'sym58044':['Symball','Single-character commands, registers, arithmetic and output / CPython WASI'],
 'chord58044':['Cholc','Chord interval pointer motion, byte cells and nested loops / CPython WASI']}
refs={k:'esolangs.org/w/index.php?title='+name.replace(' ','_')+'&oldid='+str(rev) for (k,(name,_)),rev in zip(labels.items(),(190912,70663,185929,79044,151222))}
def bits(text):return ''.join('Output '+('True' if c=='1' else 'False')+'\n' for c in text)
controls={
 'jsf58044':[('[!+!+[]]','2'),('(!+!+[])+[[]]+[[]]','-20'),('!(!+!+!![])+[![]]+[!![]]','-20'),('[][!+!+!+[]]()','\3')],
 'bin58044':[('Automatic Node A\nCompare\nAction\n'+bits('01000001')+'Stop\n','A'),
 ('Automatic Node A\nCompare\nNot False\nAction True\nFire B\nFire B\nStop\nNode B\nCompare\nAction\n'+bits('0101'),'U'),
 ('Automatic Node X\nCompare Or\nFalse\nAction False\nCopy True\n'+bits('0100000')+'Output\nStop\n','A'),
 ('Automatic Node X\nCompare Store And\nTrue\nAction True\n'+bits('0100000')+'Output\nStop\n','A')],
 'vig58044':[('MOV R1, #2\nMUL R2, R1, #11\nOPD R2\nHLT','42'),('MOV R1, #35\nWRT R1\nHLT','A'),
 ('MOV R2, #3\nloop:\nOPT R2\nSUB R2, R2, #1\nCMP R2, R0\nJGT loop\nHLT','321'),
 ('MOV R0, #H\nADD R1, R0, #1J\nOPT R1\nHLT','1J')],
 'sym58044':[("+68#\"#",'14'),("*89#'1#",'H'),("'0C'0a'0t'0_'0X",'Cat X'),("*66$+$6#\"#",'42')],
 'chord58044':[('C C Cm X','\x01'),('C C G X C X','\x01\x03'),('C C C |: Cm :| X','\0'),('C D D D X Cm X','\x03\0')]}
negative=dict(jsf58044='[[]',bin58044='Automatic Node X\nCompare\nAction\nFire missing\nStop',vig58044='MOV R23, #1',sym58044='+99',chord58044='C |: X')
def register(reg):
 import atlas23b,atlas23a,ivy50649b
 checks={
  'cursed':(atlas23a.program('sus s tea = "hey"\nvibez.spill(len(s),runtime_char_to_ascii(runtime_string_char_at(s,1)))'),'3 101\n'),
  'yaksha':('import libs.strings\ndef main() -> int:\n    t: str = "AB"\n    print(strings.get(t, 1))\n    return 0\n','66'),
  'operon506':('Select: "abcabc" => string:replaceAll("bc","x")','axax')}
 def change(k,v,args,tests,url):
  if k in prior:reg(k,v,upstream_args(k),tests+[checks[k]],url)
 for old in (atlas23b,atlas23a,ivy50649b):old.register(change)
 for k in labels:reg(k,'python',['-B','/tools/sky58044a/main.py',k],controls[k],refs[k])
