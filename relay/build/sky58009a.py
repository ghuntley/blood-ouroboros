from collections import Counter
import json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
labels={'iloc09':['ILOC','Rice ILOC virtual registers, arithmetic and byte memory / WASI C'],
 'karel09':['Karel','NCLab educational Karel robot, counting loops and display / WASI C'],
 'hiero09':['Hieroglyphic','Transliterated byte cells and STORE / WASI C'],
 'csq09':['C²','Named u8 variables, arrays and register operations / WASI C']}
labels['guess09']=['Guessing','Prefix arithmetic, memory and character expressions / WASI C']
refs=['www.clear.rice.edu/comp506/Labs/SimDoc.pdf#page=6','nclab.com/wp-content/media/2018/09/karel.pdf#page=77','esolangs.org/w/index.php?title=Hieroglyphic&oldid=78562','esolangs.org/w/index.php?title=C%C2%B2&oldid=113230','esolangs.org/w/index.php?title=Guessing&oldid=189446']
def var(n):return chr(65+n//26)+chr(65+n%26)
def table(s,k):
 assert s.isascii()
 if k=='iloc09':return s.translate({i:f'coutput {i}\n' for i in range(128)})
 if k=='csq09':return s.translate({i:var(i)+': outchar\n' for i in range(128)})
 if k=='guess09':return s.translate({i:'<\\'+chr(i) for i in range(128)})
 if k=='hiero09':return s.translate({i:('Q'+chr(i) if i!=10 else '?'+'B'*22).replace('Q'+chr(92),'Q]B')+'Š' for i in range(128)})
 return s
class Program(str):pass
def emit(s,k):
 assert s.isascii()
 if k=='karel09':
  assert s.endswith('\n')
  return 'repeat 1\n    print('+json.dumps(s[:-1])+')\n'
 chars=sorted(set(s.replace(D,'')+alpha))
 a=z=''
 if k=='iloc09':
  a=''.join(f'loadI {ord(c)} => r1\ncstore r1 => r1\n' for c in chars)
  z='halt\n'
 if k=='csq09':
  a='label _start:\n'+''.join(f'{var(ord(c))}: set {ord(c)}\n' for c in chars)
  z=''.join(f'var {var(ord(c))} u8\n' for c in chars)
 if k=='hiero09':z='R\n'
 p=Program(a+D.join(table(t,k) for t in s.split(D))+z)
 p.start=a;p.end=z;p.raw=s;p.k=k
 return p
wrap={k:lambda s,k=k:emit(s,k) for k in labels}
def niks(p):
 import teamjsr
 s=p.raw.raw
 assert s.endswith('\n') and '\n' not in s[:-1]
 raw=teamjsr.packed(s,'niks')[6:-3]
 return 'print("Q<ŠQ]BŠQ"+'+raw+'.split("").join("ŠQ<ŠQ]BŠQ")+"ŠQ<ŠQ]BŠ?'+'B'*22+'ŠR");\n'
def pack(p):
 q=json.dumps
 k=p.k
 keys='ghijklmnopqrstuvwxyzFGHIJKLMNOPQRSTUVWY' if k=='iloc09' else 'ghijklmnopqrstuvwxyz@=:;|_.?,-^%[]()'
 toks=iter(list(keys)+['Z'+c+d for c in keys for d in keys])
 chars=alpha+''.join(c for c,n in Counter(p.raw.replace(D,'')).most_common() if c not in alpha)
 alias={c:next(toks) for c in chars}
 def sub(a,b):return '.replaceAll('+q(a)+','+q(b)+')'
 def compact(s):
  raw=s.translate(str.maketrans(alias))
  calls=[]
  if k=='csq09':
   back=alias[chr(92)]
   for i in range(6):
    t='~'+str(i)
    raw=raw.replace(back*4,t)
    calls.append(sub(t,back*4))
    back=t
  return q(raw)+''.join(reversed(calls))
 left,right=p.raw.split(D)
 d=q(D)+''.join(sub(c,alias[c]) for c in alpha)
 x='('+compact(left)+'+'+d+'+'+compact(right)+')'
 for c in reversed(chars):
  v=var(ord(c))+'!' if k=='csq09' else '!'+str(ord(c))+'@'
  x+=sub(alias[c],v)
 if k=='csq09':x+=sub('!',': outchar\n')
 else:x+=sub('!','coutput ')+sub('@','\n')
 return q(p.start)+'+'+x+'+'+q(p.end[:-1])
def beez(p):return 'for i in 1..1 {\n  print('+pack(p)+')\n}\n'
def rip(p):return 'say '+pack(p)+'\n'
tests={
'karel09':[('repeat 2\n    print("go")','go\ngo\n'),('repeat 3\n    right\nprint(7*6)','42\n'),('go\nleft\nrepeat 2\n    repeat 2\n        print("ok")','ok\n'*4)],
'hiero09':[('QHŠQEXŠQLXHŠGŠQOXŠ?ŠQWXŠQOXŠQRXŠGŠQDXŠR','Hello world'),('QABŠ?IR','@!'),('Q!HNŠGR','!B')],
'iloc09':[('loadI 6 => r1\nmultI r1, 7 => r2\nwrite r2\nhalt','42\n'),('loadI 65 => r1\ncstore r1 => r0\ncoutput 0','A'),('loadI 66 => r1\nsubI r1, 2 => r2\ncstore r2 => r1\ncoutput 66','@')],
'csq09':[('label _start:\nx: set 64\nx: add 1\nx: outchar\nvar x u8','A'),('label _start:\nx: set 65\nx+1: add x\nx+1: add 1\nx+1: outchar\nx: outchar\nvar x [2]u8','BA'),('label _start:\nx: set 42\nx: itoa 1 2\nx: outchar\nx+1: outchar\nvar x [2]u8','42')]}
tests['guess09']=[('<+\\A1;','B'),('=@2;*7;6;<@2;','*'),('<+\\0/12;4;','3')]
def register(reg):
 for k,ref in zip(labels,refs):reg(k,'sky58009aguess' if k=='guess09' else 'sky58009a',[k],tests[k],ref)
