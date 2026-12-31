import re,json
from collections import Counter
D='__INSERT_TABLE__'
class Commands(str):pass
def encode(s):return s.translate({i:f'; . {i} ' for i in range(128)})
def boughs(s):
 assert s.isascii()
 x=Commands(D.join(map(encode,s.split(D)))+'~')
 x.raw=s
 return x
def gearbox(s):
 assert '"' not in s and '\n' not in s
 x=Commands('c1{"'+s+'","off"}g1')
 x.raw=s.raw
 return x
def patch(*ops):
 boxes=[];lines=[]
 for i,op in enumerate(ops):
  box=dict(id='obj-'+str(i+1),maxclass='newobj',text=op,patching_rect=[12.,12.+42*i,200.,22.])
  boxes.append(dict(box=box))
  if i:lines.append(dict(patchline=dict(source=['obj-'+str(i),0],destination=[box['id'],0])))
 return json.dumps(dict(patcher=dict(fileversion=1,boxes=boxes,lines=lines)),separators=(',',':'))
def maxpatch(s):
 x=Commands(patch('loadmess '+json.dumps(s),'tosymbol','outlet'))
 x.raw=s.raw
 return x
def printline(s):
 assert s.isascii()
 return 'PRINT '+''.join(('CHR(%d)'%ord(x) if x in '"\t\n\r' else '"'+x+'"')+';' for x in re.split('(["\\t\\n\\r])',s) if x)+'\n'
class Script(str):pass
names=['A'+chr(65+i) if i<26 else chr(65+i//26)+chr(65+i%26) for i in range(128)]
init=''.join(f'LDA {name}, 0{i}\n' for i,name in enumerate(names))
stop='LDA H, 9\n'
def scriptbody(s):return s.translate({i:'OUT '+name+'\n' for i,name in enumerate(names)})
def enscript(s):
 assert s.isascii()
 t=Script(init+D.join(scriptbody(x) for x in s.split(D))+stop)
 t.raw=s
 return t
def sbasic(s):
 if not isinstance(s,Script):return printline(s)+'END\n'
 value='+'.join(('CHR(%d)'%ord(x) if x in '"\t\n\r' else '"'+x+'"') for x in re.split('(["\\t\\n\\r])',s.raw) if x)
 program=printline(init)+'S$ = '+value+'\nT$ = "'+''.join(names)+'"\n'
 return program+'FOR I = 1 TO LEN(S$)\nPRINT "OUT "; MID$(T$, 2 * ASC(MID$(S$, I, 1)) + 1, 2); CHR(10);\nNEXT I\n'+printline(stop)+'END\n'
wrap=dict(max56037=maxpatch,gear56037=gearbox,boughs56037=boughs,sb56037=sbasic,en56037=enscript)
def dirst(s):
 if not isinstance(s,Commands):
  from ivy50637a import dirst as orig
  return orig(s)
 from ivy50637a import dirst as orig
 q=lambda x:orig(x)[4:-4]
 abc='0123456789abcdefX'
 chars='ghijklmnopqrstuvwxyABCDEFGHIJKLMNOPQRSTUVWYZ'
 tags=list(chars)+['z'+x for x in chars]+['~'+x for x in chars]
 table=dict(zip([c for c,v in Counter(s.raw+abc).most_common()],tags))
 assert set(s.raw+abc)==set(table)
 raw=D.join(x.translate(str.maketrans(table)) for x in s.raw.split(D))
 l,r=maxpatch(gearbox(boughs(D))).split(D)
 code=['csv_work.csv','cat_work_'+raw+'_.txt']
 for c in abc:code.append('rep_work_work_'+c+'_'+table[c]+'.txt')
 for c,t in sorted(table.items(),key=lambda e:-len(e[1])):
  code.append('rep_work_work_'+t+'_'+encode(c)+'.txt')
 return '\n'.join(code+['dss_'+q(l)+'.txt','dss_work.txt','dss_'+q(r)+'.txt'])
def eso(n,rev):return f'esolangs.org/w/index.php?title={n}&oldid={rev}'
data={
'en56037':('EnScript','Digit sequence accumulators, reversal, increment and output',eso('EnScript',97055),[
('LDA A, 56\nREV B, A\nOUT B\nLDA B, 9','A'),('LDA A, 69\nINC B, A\nOUT B\nLDA A, 9','F'),('LDA AZ, 097\nOUT AZ\nOUT AZ\nLDA H, 9','aa'),('LDA A, 9\nOUT A','')],'LDA A, x'),
'boughs56037':('Boughs','Prefix binary trees, mutation, branches and loops',eso('Boughs',207735),[
('; = n 3 @ n ; . + 48 n = n - n 1','321'),('. + 64 < % 2','A'),('. ? : 1 ^ ~ ~ 88 * 6 7','*'),('; . 72 . 105','Hi')],'; . 72'),
'gear56037':('Gearbox','Mechanical counter trains, labels and end gears',eso('Gearbox',93209),[
('c2{"A","B"}g1','A'),('g1c4"X" l"state"g1','state: X'),('g1c1"AB"e1','A\r'*50+'B\r'*50+'A'),('g1c3"X"c2"Y"g1','XY')],'c0"A"g1'),
'max56037':('Max','Cycling 74 Max patch cords, load messages, operators and outlets','docs.cycling74.com/reference/loadmess/',[
(patch('loadmess 6','* 7','outlet'),'42'),(patch('loadmess 14','- 3','+ 2','outlet'),'13'),(patch('loadmess "a b"','tosymbol','outlet'),'a b'),(patch('loadmess 4','> 5','outlet'),'0')],patch('loadmess 5','bogus','outlet')),
'sb56037':('SBASIC','Kaypro S-BASIC scalar assignment, arithmetic, CHR and PRINT','kayprojournal.com/images/b/b2/Intro_to_software_7_9_Mar_1984.pdf#page=32',[
('S$ = "AB"\nFOR I = 1 TO LEN(S$)\nPRINT CHR(ASC(MID$(S$, I, 1))+1);\nNEXT I','BC'),('PRINT "Hello"','Hello\n'),('ROW = 33\nPRINT CHR(ROW + 32);','A'),('PRINT CHR(6*7); "yes"; CHR(33);','*yes!'),('PRINT CHR(27); "="; CHR(32);','\x1b= ')],'PRINT CHR(300);')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():reg(k,'python',['-B','/tools/sun56037a/guest.py',k],t,ref)
