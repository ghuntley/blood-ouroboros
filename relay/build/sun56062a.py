import arc53862a as prev
D=prev.D
A=prev.A
def carry(text,data):return prev.carry(text,data)
# Assign small edge numbers to the characters used in Confusion source.
abc='o();0123456789>-,.'
def edge(c):return str(abc.index(c))
def ko(t):return t.translate({ord(c):'o\\'+edge(c) for c in abc})
khead=''.join('a\\%d\\%s'%(ord(c),edge(c)) for c in abc)
def kol(s):
 return carry(khead+D.join(ko(t) for t in s.split(D)),s.data)
def emanator(s):
 text=s.data
 dictionary=['']+[ko(prev.cword(ord(c))) for c in A]+[ko(prev.output(i)) for i in range(128)]+list(map(chr,range(128)))
 tape=[9,0,-1,-4,0,9,-18,0,0,8,-5,6,4,4,2,0,-9,1]+[0]*len(dictionary)
 lit=len(tape);tape.extend(range(128))
 for i,phrase in enumerate(dictionary):
  tape[18+i]=len(tape)
  for c in phrase:tape.extend([-4,lit+ord(c),1])
  tape.extend([0,5,1] if i else [-4,1,1])
 tape[4]=len(tape);tape.extend(146+ord(c) for c in khead+ko(prev.cprefix))
 return '.'.join(map(str,tape))+'.'+prev.tr(text,lambda i:str(i+18)+'.')+'0'
def phena(s):return carry(prev.phena(s)+'\n',s)
# Place cells in the order of the frequent transitions of Phena tokens.
alpha='Jjiuyphe namo.\n'
def move(i,j):return ('4' if j>i else '3')+'}'*abs(i-j) if i!=j else ''
init='a{'+''.join('1'+'}'*ord(c)+'4}' for c in alpha)+move(len(alpha),alpha.index(' '))
def shape(t):
 out=[];i=alpha.index(' ')
 for c in t:
  q=alpha.index(c);out.append(move(i,q)+'5}');i=q
 return ''.join(out)
def curly(s):
 h,f=s.split(D);assert h.endswith(' ')
 table={ord(c):chunk(c) for c in prev.chars}
 body=D.join(t.translate(table) for t in s.data.split(D))
 return carry(init+shape(prev.pstart)+body+shape('.\n')+'9}\n',s.data)
# String variables used by Rao are single-letter identifiers.
def symbols(n):
 return '!'*(n//100)+','*(n//10%10)+'.'*(n%10)
def letter(c):return 'rao@'+symbols(ord(c))
def lit(t):return 'rao"'+''.join(map(letter,t))+'rao"'
def variable(i):return 'rao$'+letter('defghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'[i])
def chunk(token):return shape(prev.say(token))
def key(c):return variable(A.index(c))+'rao+'
def rao(s):
 digits=s.data
 def alias(c):return variable(len(A)+prev.chars.index(c))+'rao+'
 # Preserve context across token and table boundaries by emitting paths ending on the space cell.
 header=prev.pstart
 assert header.endswith(' ')
 start='rao:)\n'
 for i,t in enumerate([prev.tokens(c) for c in A]+list(prev.chars)):
  start+=variable(i)+'rao='+lit(chunk(t))+'\n'
 # Compact the initialization by giving each repeated instruction its own string.
 parts=header.split()
 names={w:variable(i+len(A)+len(prev.chars)) for i,w in enumerate(sorted(set(parts)))}
 for w,v in names.items():start+=v+'rao='+lit(shape(w+' '))+'\n'
 start+='rao#'+lit(init)+'rao+'+''.join(names[w]+'rao+' for w in parts)
 end=lit(shape('.\n')+'9}')+'\nrao:('
 return carry(start+D.join(t.translate({ord(c):alias(c) for c in prev.chars}) for t in digits.split(D))+end,(start,digits,end))
def subx(s):
 prefix,text,suffix=s.data
 alt='ABCDEFGHIJKL'
 keys=[chr(i) for i in range(33,127) if chr(i) not in A+alt+'"\\;']
 chars=sorted(set(prefix+suffix))
 assert len(chars)<=len(keys)
 codes=dict(zip(chars,keys))
 def enc(x):return x.translate(str.maketrans(codes))
 code=prev.subx(prev.carry('',text))
 code=code.replace(prev.direct(prev.pstart),'').replace(prev.direct('.'),'')
 code=code.replace('be "','be "'+enc(prefix)).replace('"/imm32\n8b *esi',enc(suffix)+'"/imm32\n8b *esi')
 entries={**{c:key(c) for c in A},**{c:variable(len(A)+i)+'rao+' for i,c in enumerate(alt)},**{key:x for x,key in codes.items()}}
 code=code.split('Map:\n')[0]+'Map:\n'
 code+=''.join('Part'+str(i)+'/imm32\n' if chr(i) in entries else '0/imm32\n' for i in range(128))
 for c,t in entries.items():
  code+='Part'+str(ord(c))+':\n%x/imm32\n'%len(t)+' '.join('%02x'%ord(b) for b in t)+'\n'
 return code
def letters(s):return sorted(set(A+s.replace(D,'')))
def mapping(s):
 available=''.join(chr(i) for i in range(33,127) if chr(i) not in A+';"\\')
 keys=A+available
 return dict(zip(A+''.join(c for c in letters(s) if c not in A),keys))
jamout='guysTheImposterIs '
def jam(s):
 names=mapping(s);assert len(names)==len(letters(s))
 head=''.join(k+' hasCompleted '+str(ord(c))+' tasks;' for c,k in names.items())
 def say(t):return t.translate({ord(c):jamout+k+';' for c,k in names.items()})
 return carry(head+D.join(say(t) for t in s.split(D)),(head,D.join(t.translate(str.maketrans(names)) for t in s.split(D))))
def op(c,k=0):
 return c+k.to_bytes(3,'little').decode('ascii')
def proto(s):
 head,body=s.data
 buf=bytearray(b" "*8192)
 def at(n,code):
  assert len(code)+n<=len(buf)
  buf[n:n+len(code)]=code.encode('ascii')
 def literal(t):return ''.join(op('A',ord(c))+op('.') for c in t)
 def step(pc,load):
  text=''
  for i in range(1,4):
   text+=op('a',load+i)
   if i==1:text+=op('B',1)
   text+=op('+')+op('c',load+i)
   if i<3:text+=op('e',pc+len(text)+5)+op('B')
  return text+op('j',load)
 # Two traversal loops. The first emits the declarations, the second wraps variable names.
 at(0,op(chr(2))+op('a',2048)+op('B')+op('=',256)+op('.')+op('j',512))
 at(512,step(512,4))
 at(256,op('a',8192)+op('B')+op('=',1280))
 at(768,literal(jamout)+op('j',1024))
 at(1024,op('A')+op('.')+literal(';')+op('j',1536))
 # Copy the current value into the immediate operand of A at 1024.
 at(268,op('+')+op('c',1025)+op('j',768))
 at(1536,step(1536,256))
 assert len(head)<6144
 at(1280,op(chr(0)));at(2048,head+chr(0))
 return buf.decode('ascii')+body+'\0\n'
def table(d,k):
 if k=='kol62':return d.translate({ord(c):ko(prev.cword(ord(c))) for c in A})
 if k=='curly62':return d.translate({ord(c):chunk(prev.tokens(c)) for c in A})
 if k=='rao62':return d.translate({ord(c):key(c) for c in A})
 if k=='jam62':return d.translate({ord(c):jamout+c+';' for c in A})
 return d
wrap={'kol62':kol,'curly62':curly,'rao62':rao,'jam62':jam,'proto62':proto}
host={'emanator':emanator,'phena':phena,'subx62':subx}
labels={'kol62':['Kolmogorov','Addressed byte graph with edge joins and loops / C WASI'],
 'curly62':['Left Curly Brace Symbol','Straight path commit machine / C WASI'],
 'rao62':['Rao','Unary decimal expressions and string variables / C WASI'],
 'jam62':['JamogusLamogusAmogus','Numeric variables and conditional vent interpreter / C WASI'],
 'proto62':['Protogen','Fixed-width binary register machine and code stores / C WASI']}
def pp(*args):return op(chr(2))+''.join(op(*t) for t in args)+op(chr(0))
def numeric(d):return 'rao~rao@'+symbols(ord(str(d)))
def program(body):return 'rao:)\n'+body+'\nrao:('
tests={
'kol62':[(r'a\65\1o\1','A'),(r'+*\64+*\2o*','B'),(r'a\51\1[\1o\1-\1\17]','3"\x11')],
'curly62':[('a1'+'}'*65+'5}9}','A'),('a1'+'}'*71+'1}5}1}5}9}','HI'),('a1'+'}'*68+'4}1'+'}'*42+'5}3}2}5}9}','*C')],
'rao62':[(program('rao#'+lit('Hi')),'Hi\n'),(program('rao#'+numeric(6)+'rao*'+numeric(7)),'42\n'),(program(variable(1)+'rao='+lit('X')+'\nrao#'+variable(1)+'rao+'+variable(1)),'XX\n')],
'jam62':[('x hasCompleted 64 tasks;completeTask x;guysTheImposterIs x;','A'),('x hasCompleted 33 tasks;twoAmogus x;guysTheImposterIs x;','B'),('z hasCompleted 65 tasks;addNewVent m;guysTheImposterIs z;completeTask z;ventIf z lessSus 68 m;','ABC')],
'proto62':[(pp(('A',72),('.',),('A',105),('.',)),'Hi'),(pp(('A',20),('B',22),('+',),('c',21),('A',0),(':',)),'42'),(pp(('A',33),('B',32),('>',20),('A',42),('.',)),'!')]}
bad={'kol62':r'o\3','curly62':'a1}5}','rao62':program('rao#'+variable(1)),'jam62':'vent x;','proto62':pp(('a',1024))}
def register(reg):
 for k,id in zip(wrap,[99036,168353,51882,177697,140058]):
  reg(k,'sun56062a',[k],tests[k],'esolangs.org/w/index.php?title='+labels[k][0].replace(' ','_')+'&oldid='+str(id))
