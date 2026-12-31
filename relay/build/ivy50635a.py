import json,re
D='__INSERT_TABLE__'
class Framed(str):pass
def frame(t,s):
 a=Framed(t);a.src=s
 return a
def digits(text,fmt):return D.join(''.join(fmt%ord(c) for c in s) for s in text.split(D))
def dpl(s):
 assert s.isascii() and '\x00' not in s
 p='LDX #12\nloop: LDA [X]\nCMP #0\nJZ done\nPUTC\nINC X\nJMP loop\ndone: HALT\n'
 for x in re.findall(r'[^"\n\r]+|.',s,re.S):
  p+=('.WORD '+str(ord(x)) if x[0] in '"\n\r' else '.ASCII "'+x+'"')+'\n'
 return p+'.WORD 0\n'
prefix='055+59*1+48*2+"'
suffix='"48*2+(a).ô{a}§\n'
def stacking(s):
 assert s.startswith('"') and s.endswith('".\n') and '"' not in s[1:-3]
 return frame(prefix+s[1:-3][::-1].replace(D[::-1],D)+suffix,s)
def lispy(s):
 import arc49735a
 p=arc49735a.lispy(s.src).split(' (var a (n.split')[0]
 def put(t):return '(std.out.puts (String.fromCharCode '+' '.join(str(ord(x)) for x in t)+'))'
 return p+' '+put(prefix)+' (std.out.puts n) '+put(suffix)+'\n'
def ursl(s):
 assert s.isascii()
 return frame(digits(s,'v0%d-w0')+'\n',s)
def ramda(s):
 import orbit17b
 a=orbit17b.ramdascript(s.src+'\n')[13:-2]
 return "(console.log (join '' (map (fn [c] (concat 'v0' (concat (toString (c.charCodeAt 0)) '-w0'))) (split '' "+a+"))))\n"
def sqrt(s):
 assert s.isascii()
 return frame(digits(s,'o=%d+0\n'),s)
def valk(s):
 return 'let s = '+json.dumps(s.src)+'; let i = 0; while i < s.length { console.log("o="+s.charCodeAt(i)+"+0"); i = i+1; }\n'
wrap={'dpl35':dpl,'stack35':stacking,'ursl35':ursl,'sqrt35':sqrt}
def dyn(d,k):
 if k=='ursl35':return digits(d,'v0%d-w0')
 if k=='stack35':
  import arc49735a
  return arc49735a.amit(d)
 if k=='sqrt35':return digits(d,'o=%d+0\n')
 if k=='ln35':return digits(d,'write(%d) ')
 if k=='alph35':return alphabet(d)
 return d
def rill(item):
 from teamjsat import codes,q,emit,head
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 letters=set(''.join(codes.values()))
 sep,zero,one=[c for c in '#/&@%!~' if c not in chars][:3]
 lookup={c:sep+format(i,'05b').replace('0',zero).replace('1',one) for i,c in enumerate(sorted(letters&chars))}
 t=chr(9)
 x=q(t+s)
 for c in sorted(chars):
  bits=emit(c).translate(str.maketrans(lookup))
  x+=' -> .replace_all('+q(re.escape(c) if c in r'\.^$()[]{}?*+|' else c)+','+q(bits)+')'
 for c,v in [(m,k) for k,m in lookup.items()]+[(t,head)]:x+=' -> .replace_all('+q(c)+","+q(v)+')'
 return x+'\n'
init='1 !nop()\n'+''.join('%d get(%d) !nop()\n'%(i,i-1) for i in range(2,128))+'128 '
def ln(s):
 assert s.isascii() and '\0' not in s
 return frame(init+digits(s,'write(%d) ')+'\n',s)
def qml(s):
 import atlas27d
 return atlas27d.qml('property string payload: '+json.dumps(init)+'+'+json.dumps(s.src)+'.split("").map(c=>"write("+c.charCodeAt(0)+") ").join(""); Component.onCompleted: console.log(payload)')
def letter(i):
 if not i:return 'zo'
 return 'u'+''.join('pa'+('pua' if b=='1' else '') for b in bin(i)[3:])+'o'
lut={i:letter(i) for i in range(128)}
def alphabet(d):return d.translate(lut)
def alph(s):
 assert s.isascii()
 return frame(D.join(map(alphabet,s.split(D)))+'\n',s)
def hot(s):
 return '(def lut (list '+' '.join(map(json.dumps,lut.values()))+')) (def s '+json.dumps(s.src)+') (def t (s.split "")) (def m (t.map (lambda (c) (get lut (c.charCodeAt 0))))) (console.log (m.join ""))\n'
wrap.update(ln35=ln,alph35=alph)
labels={k:[title,desc+' subset / CPython WASI'] for k,title,desc in [
 ('dpl35','8 digits, infinite digytes','DPL-8 decimal arithmetic, labels, indexed addressing and data directives'),
 ('stack35','Stacking','Dual stacks, register, arithmetic, labels and conditional jumps'),
 ('ursl35','URSL','Ten registers, ALU, stack and output'),
 ('sqrt35','SQRT','Grouped expressions, variables, arithmetic and bitwise operations'),
 ('ln35','Lnlang','Sequential numbered lines with accumulated calls, comparisons and modifiers'),
 ('alph35','Alphabetack','Box, stack, arithmetic, reversal and output')]}
refs=dict(zip(labels,['8_digits,_infinite_digytes&oldid=185568','Stacking&oldid=19954','URSL&oldid=94827','SQRT&oldid=26273','Lnlang&oldid=112169','Alphabetack&oldid=166802']))
controls={
 'dpl35':[('LDA #6\nMUL #7\nOUT\nHALT','00000042'),('LDA #12345678\nSWAPD\nOUT\nHALT','56781234'),('LDA #64\nINC A\nPUTC\nHALT','A')],
 'stack35':[('76*#§','42'),('"!iH"...§','Hi!'),('7fsp#§','7')],
 'ursl35':[('v165-w1','A'),('v18-v29-m12w1','H'),('v398-u3z3p4w4','b')],
 'sqrt35':[('o=20+20+15+15+2','H'),('a=8*8\no=a+1','A'),('o=126&99','b')],
 'ln35':[('1 !nop() !nop()\n2 get(1) get(1)\n3 print(2)','4'),('1 ~nop()\n2 print(1)','-1'),('1 nop()\n2 !get(1)\n3 lt(1,2)\n4 print(3)','1')],
 'alph35':[('upapav','4'),('upzgnv','-1'),('uppqv','2')]}
bad=dict(dpl35='BAD',stack35='{missing}§',ursl35='p3',sqrt35='o=1',ln35='1 get(2)',alph35='a')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50635a/'+k+'.py'],controls[k],'esolangs.org/w/index.php?title='+refs[k])
