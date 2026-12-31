import re
D='__INSERT_TABLE__'
class Code(str):pass
def code(t,s):
 x=Code(t);x.data=getattr(s,'data',s);return x
def hop(s):
 assert s.isascii()
 return s.translate({i:'3_'+str(i)+'/' for i in range(128)})
def hs(s):return code(D.join(map(hop,s.split(D))),s)
defs='''DEFINE R0 0
DEFINE R1 1
DEFINE R2 2
DEFINE R3 3
DEFINE ADDUI E1000F
DEFINE LOADUI E0002D2
DEFINE LOADXU8 0503A
DEFINE JUMP.Z E0002C9
DEFINE JUMP 3C00
DEFINE FPUTC 42100200
DEFINE HALT FFFFFFFF
'''
def mzero(s):
 assert '"' not in s and '\0' not in s
 return code(defs+'''LOADUI R1 0
LOADUI R2 0
LOADUI R3 $data
:again
LOADXU8 R0 R2 R3
JUMP.Z R0 @done
FPUTC
ADDUI R2 R2 1
JUMP @again
:done
HALT
:data
"'''+s+'"\n',s)
def efl(s):
 assert "'" not in s and s.endswith('\n')
 return code("procedure\nwrite(6,'"+s[:-1].replace('\n',"')\nwrite(6,'")+"')\nend\n",s)
def sm(s):
 t='output ( - .end 3 ) 3\ncopy 2 .end 1\n'
 for x in re.split('(["\n])',s):
  if x:t+=(str(ord(x)) if x in ['"','\n'] else '"'+x+'"')+'\n'
 return code(t+'.end\n0\n0\n',s)
wrap={'hops34':hs,'mzero34':mzero,'efl34':efl,'smisc34':sm}
info={
'hops34':('Hopscotch (Asa-z)','Relative jump literals, stack arithmetic, register output','esolangs.org/w/index.php?title=Hopscotch_(Asa-z)&oldid=193077',[('3_65/','A'),('3_33>3_2>*/','B'),('3_60>3_7>+/','C')],'<'),
'mzero34':('M0','Macro assembler, relocations and Knight byte machine','github.com/oriansj/stage0/tree/c8fdb103b0bc03081883c2832a3608a3cb44d3bf',[(mzero('OK'),'OK'),(defs+'LOADUI R0 65\nFPUTC\nHALT','A'),(defs+'LOADUI R2 30\nADDUI R0 R2 20\nFPUTC\nHALT','2')],defs+'JUMP @unknown'),
'efl34':('EFL','EFL procedure, integer expressions, unit 6 record output','www.tuhs.org/cgi-bin/utree.pl?file=4.3BSD/usr/src/usr.bin/efl/gram.exec',[(efl('ab\n'),'ab\n'),('procedure\ninteger k\nk = 3*2\nwrite(6,k:i(1))\nend','6\n'),('procedure\nwrite(6,5-4:i(1))\nend','1\n')],'procedure\nwrite(6,x)\nend'),
'smisc34':('SMISC','Mutable line memory, string expansion, labels and Polish expressions','esolangs.org/w/index.php?title=SMISC&oldid=199835',[(sm('Test\n'),'Test\n'),('+ 40 25\noutput 1 1\ncopy 2 4 2\n0\n0','A'),('swap 1 4 5\noutput 2 4\ncopy 3 6 1\n66\n67\n0\n0\n0','CB')],'output 10 2')}
def alias(i):
 c=chr(i)
 return c if 33<=i<=126 and c not in '!;`[]{}=' else '!%03d'%i
def aliases(s):return s.translate({i:alias(i) for i in range(128)})
def packed(s):
 return s.translate({i:alias(i)+';' for i in range(128)})
def bits(t):
 return '['+';'.join(('y' if b=='1' else 'n') for c in t for b in format(ord(c),'016b'))+']'
def foreach(s):
 raw=s.data;start=s.index('3_')
 # Locate the output stream between the initializer and its trailing quote.
 assert s.startswith(hop(raw[:1]),start)
 end=s.find('"',start)
 assert s[start:end]==hs(raw)
 def chunk(text):return bits(text).replace('n','bit0').replace('y','bit1')
 hdr='bit0 := []; bit1 := [bit0]; '
 for i in [*range(110),*range(111,121),*range(122,128),110,121]:
  hdr+=alias(i)+' := '+chunk(hop(chr(i)))+'; '
 for name,txt in [('begin',s[:start]),('finish',s[end:])]:
  hdr+=name+' := '+chunk(txt)+'; '
 hdr+='main param word := [begin;'
 tail='finish] => elem := word => io.out elem;'
 t=Code(hdr+(';' + D + ';').join(packed(x).rstrip(';') for x in raw.split(D))+';'+tail)
 t.fields=(hdr,aliases(raw),tail)
 return t
def abap(s):
 a,b,c=s.fields
 assert '`' not in a+b+c
 return 'REPORT zexpand.\nDATA(stream) = `'+b+'`.\nREPLACE ALL OCCURRENCES OF PCRE `(![0-9]{3}|.)` IN stream WITH `$1;`.\nWRITE `'+a+'` NO-GAP.\nWRITE stream NO-GAP.\nWRITE `'+c+'` NO-GAP.'
wrap.update(foreach34=foreach,abap34=abap)
info.update({
'foreach34':('Foreach','Immutable arrays, iteration and UTF-16 bit output','esolangs.org/w/index.php?title=Foreach&oldid=197852',[
 ('n := []; y := [n]; main p i := '+bits('x')+' => io.out i;','x'),
 ('n := []; y := [n]; a := '+bits('ok')+'; main p i := [a;a] => j := i => io.out j;','okok'),
 ('n := []; y := [n]; a := '+bits('A')+'; b := '+bits('B')+'; main p i := [b;a;b] => j := i => io.out j;','BAB')],'main p x := [z] => io.out x;'),
'abap34':('ABAP','Report expressions, string replacements and list output','github.com/SAP-samples/abap-cheat-sheets/blob/main/07_String_Processing.md',[
 ('REPORT zdemo.\nDATA(s) = `ab`.\nREPLACE ALL OCCURRENCES OF PCRE `(.)` IN s WITH `$1;`.\nWRITE s NO-GAP.','a;b;'),
 ('REPORT zdemo.\nDATA(a) = `hello`.\nWRITE a NO-GAP.\nWRITE `!` NO-GAP.','hello!'),
 ('REPORT zdemo.\nDATA(b) = `abc`.\nREPLACE ALL OCCURRENCES OF `b` IN b WITH `---`.\nWRITE b NO-GAP.','a---c')],'REPORT zdemo.\nWRITE missing NO-GAP.')})
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in info.items()}
def register(reg):
 for k,(name,description,ref,examples,negative) in info.items():reg(k,'python',['-B','/tools/ivy50634a/run.py',k],examples,ref)
def table(d,k):
 if k=='foreach34':return packed(d).rstrip(';')
 if k=='abap34':return d
 return hop(d)
