import json
D='__INSERT_TABLE__'
class Layer(str):pass
def enc(c):return f'({ord(c):02X}):'
def inter(s):return s.translate({i:'P'+chr(i) for i in range(128)})
def table(d,k):
 if k in ('hexar45','probie45'):
    t=d.translate({i:enc(chr(i)) for i in range(128)})
    return inter(t) if k=='probie45' else t
 return d
def hexar(s):
 assert s.isascii()
 p=Layer(D.join(table(x,'hexar45') for x in s.split(D)))
 p.raw=s
 return p
def probie(s):
 p=Layer('>.→.'+D.join(inter(x) for x in s.split(D))+'X.<<')
 p.raw=s.raw
 return p
def q(s):return json.dumps(s).replace(';',r'\u003b').replace('}',r'\u007d').replace('{',r'\u007b')
def nya(p):
 cases=['(__x=='+q(chr(i))+')?{⎕ ← '+q(inter(enc(chr(i))))+'}' for i in range(128)]
 return '⎕ ← ">.→.";x(str) ← "";P '+q(p.raw)+';P "☃";↕;p x;(__x≠"☃")?-{'+';'.join(cases)+';p x}-;⎕ ← "X.<<"'
def chamber(body):return 'Test Chamber 3\nE < ? [M] . . CW |\nChell\nWalk Forward 2\nPick Up\n'+body+'\nWalk Forward 1\nPlace Down\n'
def portal(s):
 assert '\n' not in s and '”' not in s
 return chamber('Add “a” to Memory Cube with Value “'+s+'”')
def ls(s):
 assert s.endswith('\n')
 return '>>>text>>0>str|_t = '+json.dumps(s[:-1])+'|>_t\n>>>show>>1>nul|p[$]|>nul\n'
wrap=dict(list45=ls,portal45=portal,nya45=nya,probie45=probie,hexar45=hexar)
info={
'list45':('ListScript','Indexed function pipeline with unary calls and conditionals',98167,'>>>bad>>0>int|p[_x]|>$',[
 ('>>>show>>1>nul|p[$]|>nul\n>>>start>>0>int|_x=6*7|>_x','42\n'),
 ('>>>start>>0>int||>5\n>>>inc>>1>int||>$+1\n>>>show>>2>nul|p[inc[inc[$]]]|>nul','8\n'),
 ('>>>start>>0>int||>1\n>>>show>>1>nul|[$==1]?(p[2])(p[3]);p[4]|>nul','2\n4\n')]),
'portal45':('Portallang','One-row chamber, weighted memory cube, output button and repeats',205634,portal('X').replace('Pick Up','Face E'),[
 (portal('Hello World!'),'Hello World!'),
 (chamber('Add “a” to Memory Cube with Value 7\nEdit Memory Cube’s “a” to be a*6'),'42'),
 (chamber('Add “b” to Memory Cube with Value 3\nMake “b” Unprintable\nAdd “a” to Memory Cube with Value 0\nRedo Chamber b times:\n    Edit Memory Cube’s “a” to a+b'),'9'),
 (portal('x').replace('Walk Forward 1','Walk Forward 0'),'')]),
'nya45':("Nya~*kwrgsfish+-HQ9\x60:'\"rbtAzxdi8",'Protected stack, typed variables, conditionals, loops and arithmetic',158453,'p x',[
 ('x(int) ← 6;M x 7;⎕ ← __x','42'),
 ('x(int) ← 3;(__x≠0)?-{⎕ ← __x;S x 1}-','321'),
 ('x(str) ← "";P "AB";p x;(__x=="B")?{⎕ ← "yes"}','yes'),
 (nya(probie(hexar('ab'))),probie(hexar('ab')))]),
'probie45':('Probie','Mutable field, variable stride, probe, memory and persistent operations',74529,'>.',[
 ('↓P...........<\n.HELLO WORLD!.','HELLO WORLD!'),
 ('↓SXP+X<\n.0.a2..','ab'),
 ('↓!P!PX<\n.A..B..','B'),
 ('>.→.PAPBX.<<','AB')]),
'hexar45':('Hexar','Addressed cell tape, arithmetic and conditional jumps',73330,'(2711)',[
 ('(28)++=','42'),('(3)\n=-{1}','321'),('(1)[1](2)<2>\n(0)\n(41):,','A41')])}
compiled=('probie45','hexar45')
labels={k:[v[0],v[1]+' subset / '+('WASI SDK 35' if k in compiled else 'CPython WASI')] for k,v in info.items()}
bad={k:v[3] for k,v in info.items()}
refs={k:'esolangs.org/w/index.php?oldid='+str(v[2]) for k,v in info.items()}
def register(reg):
 for k,v in info.items():
    reg(k,'arc53845a' if k in compiled else 'python',[k] if k in compiled else ['-B','/tools/arc53845a/main.py',k],v[4],refs[k])
