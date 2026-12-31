import collections,re
D='__INSERT_TABLE__'
dynamic='0123456789abcdefX'
class Expansion(str):pass
def mig(s):return s.translate({i:str(i)+'>,' for i in range(128)})
def ran(s):return s.translate({i:f'{i-1}-{i+1} ' for i in range(1,128)})
def expand(s,fn,pre,post):
 assert s.isascii()
 t=Expansion(pre+D.join(fn(x) for x in s.split(D))+post)
 t.plain=s
 return t
def migol12(s):return expand(s,mig,'','0<0')
def range12(s):return expand(s,ran,'2-1 ','A-0')
def enema12(s):
 raw=s.plain
 assert migol12(raw)==s
 def spell(data):return '"'+data[::-1]+'"'+'O'*len(data)
 # Reserve the dynamic alphabet and all syntax used by output macros.
 pool=[chr(i) for i in range(33,127) if chr(i) not in dynamic+'":OQ~{' + chr(96)+';\\/$|<>']
 pool=[c for c in pool if c!="@"][:45]
 table={c:c for c in dynamic};table[chr(96)]="@"
 for c,_ in collections.Counter(raw).most_common():
  if c not in table:table[c]=pool.pop() if pool else spell(mig(c))
 defs=''.join(':'+v+spell(mig(c))+'Q:' for c,v in table.items() if len(v)==1)
 return defs+D.join(x.translate(str.maketrans(table)) for x in raw.split(D))+spell('0<0')+'~'
def luigi12(s):
 raw=s.plain
 assert range12(raw)==s
 pool=[chr(i) for i in range(33,127) if chr(i) not in dynamic+'";<>|/\\$']
 table={c:c for c in dynamic}
 table['@']=chr(96);pool.remove(chr(96))
 pool=[c for c in pool if c not in "[{(]}):?'~%#!@"]
 pool.sort(key=str.isalnum)
 for c,_ in collections.Counter(raw).most_common():
  if c not in table:table[c]=pool.pop()
 a,b=pool.pop(),pool.pop()
 rules=[(a,'2-1 '),(b,'A-0')]+[(v,ran(c)) for c,v in table.items()]
 word=a+D.join(x.translate(str.maketrans(table)) for x in raw.split(D))+b
 return ';'+word+';'+''.join(c+';'+value+';' for c,value in rules)
def flip12(s):
 assert '\n' not in s
 return '!'+s+'\nd(1,1) p h\n'
def sar12(s):
 assert s.endswith('\n') and not set(s)&set('"|')
 return 'version 8\nstart now\n'+''.join(f'{i}>|||echo "{x}"|\n' for i,x in enumerate(s[:-1].split('\n')))
def nowut12(s):
 assert s.isascii() and '\0' not in s
 db=['"'+p+'"' if p not in ('"','\n') else str(ord(p)) for p in re.findall('[^"\n]+|["\n]',s)]
 return 'sectiondata\nmsg: db '+','.join(db)+',0\nsectioncode\nstart!\ngosub initplatform\nbeginfunc\ncallex ,printnt,msg.a\nendfunc\nend\n'
def dyn(d,k):return mig(d) if k=='migol12' else ran(d)
def es(x):return 'esolangs.org/w/index.php?oldid='+str(x)
spec={
'migol12':('Migol 09','Signed 32-bit memory, assignment chains, conditional output',es(122059),[
('0<6<$*7,[0]>-','42'),('1<2,2<65,[[1]]>','A'),('65>?=0,66>?>0,67>?>1','AC')]),
'enema12':('Enema','Stack, memory and redefined opcodes',es(97064),[
('89*7-O~','A'),(':x"ba"OOQ:xx~','abab'),('4"X"P4GO~','X')]),
'range12':('95-98','Integer lists, exclusive ranges and filters',es(208095),[
('2-1 64-68 A-0','ABC'),('64-67 65-0 X-0','A'),('2-1 89-91 0-0 90-92 A-0','Z[')]),
'luigi12':('Luigi','Parallel context-sensitive L-system generation',es(154653),[
(';abba;a;b;b;ab;','bababb'),(';abc;b;B;a<b;Y;a<b>c;Z;','aZc'),(';010;0;01;1;10;','011001')]),
'flip12':('Flippant','Indexed string insertion, deletion, character codes, jump',es(64373),[
('abc\nf(2,3) p h','bcabc'),('abc\na(2) p h','a98c'),('hello\ns(3) p d(2,4) p h','ho')]),
'sar12':('P2tas','Timed framebulks, console output and nested repeat','wiki.portal2.sr/index.php?title=TASing&oldid=2175',[
('version 8\nstart now\n0>|||echo "ab";echo c|','ab\nc\n'),
('version 8\nstart now\nrepeat 3\n+2>||J|echo go|\nend','go\ngo\ngo\n'),
('version 8\nstart now\nrepeat 2\n+1>|||echo x\nrepeat 2\n+3>|||echo y\nend\nend','x\ny\ny\nx\ny\ny\n')]),
'nowut12':('NOWUT','Byte data, locals, while loops and PIO routines','rosettacode.org/w/index.php?title=Gray_code&oldid=419043#NOWUT',[
(nowut12('ok\n'),'ok\n'),
('sectioncode\nstart!\nbeginfunc\nlocalvar i.d\ni=6*7\ncallex ,printhex8,i\nendfunc\nend','2A'),
('sectioncode\nstart!\nbeginfunc\nlocalvar i.d\ni=0\nwhileless i,3\ncallex ,printhex8,i\ni=_+1\nwend\nendfunc\nend','000102')])}
fast={'migol12','range12'}
labels={k:[n,d+(' / QuickJS WASI' if k in fast else ' / CPython WASI')] for k,(n,d,r,t) in spec.items()}
wrap={k:globals()[k] for k in labels}
def register(reg):
 for k,(_,_,ref,tests) in spec.items():
  if k in fast:reg(k,'qjs',['--std','--script','/tools/spr52012a/'+k+'.js'],tests,ref)
  else:reg(k,'python',['-B','/tools/spr52012a/main.py',k],tests,ref)
