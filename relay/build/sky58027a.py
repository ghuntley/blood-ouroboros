import json
D='__INSERT_TABLE__'
class Source(str):pass
def source(t,s):
 r=Source(t);r.target=s;return r
def charset(s):return sorted(set(s.replace(D,'')+'0123456789abcdefX'))
def expand(s,f):return D.join(x.translate({ord(c):f(c) for c in set(x)}) for x in s.split(D))
def literals():
 paths={0:''};queue=[0]
 for i in queue:
  for op,j in [('1',i+1),('s',i-1),('E',2*i),('t',i*i)]:
   if j not in paths and 0<=j<=256:paths[j]=paths[i]+op;queue.append(j)
 return paths
lit=literals()
def resetbyte(c):return 'R'+lit[ord(c)]+'r'
def reset(s):return source(expand(s,resetbyte)+'T',s)
ops='rest'+chr(96)+'1REST'
encoder=str.maketrans(ops,'FGHIJABCDE')
def starstuff(s):return source(D.join(t.translate(encoder) for t in s.split(D)),s)
def encoded(c):return resetbyte(c).translate(encoder)
def remap(s,avoid):
 chars=charset(s)
 choices=iter(c for c in (chr(i) for i in range(33,127)) if c not in avoid and c not in chars)
 d={c:next(choices) if c in avoid else c for c in chars}
 return expand(s,d.__getitem__),d
def glammar(s):
 raw=s.target.target
 t,d=remap(raw,'\n"\\~$')
 code='start(out>):map(>"'+t+'",out>).\n'
 for c,a in d.items():
  code+='map(>s,"'+encoded(c)+'"+v>):compare(>s,>"'+a+'",r>,k>),equal(>k,>empty),map(>r,v>);\n'
 return source(code+'map(>s,"E">):equal(>s,>empty).\n',s)
def key(c):return str(ord(c))
def towelpre(s):
 return ''.join('make '+key(c)+'\npush '+key(c)+' '+key(c)+'\n' for c in charset(s))
def towelchar(c):return 'letter '+key(c)+'\n'
def towel(s):return source(towelpre(s)+expand(s,towelchar),s)
def fleng(s):
 t=s.target
 code='-initialization(main).\nmain:-write_file(stdout,'+json.dumps(towelpre(t))+',D),walk('+json.dumps(t)+',D).\n'
 for c in charset(t):
  code+='walk(['+str(ord(c))+'|Xs],[]):-write_file(stdout,"letter '+key(c)+'\\n",D),walk(Xs,D).\n'
 code+='walk([],[]):-true.\n'
 return code.translate({ord(c):'\\u%04x'%ord(c) for c in "%!'#&*+/<{}"})
wrap=dict(fleng27=fleng,towel27=towel,glammar27=glammar,starstuff27=starstuff,reset27=reset)
def table(d,k):
 return expand(d,{'towel27':towelchar,'starstuff27':encoded,'reset27':resetbyte}[k]) if k in ('towel27','starstuff27','reset27') else d
labels={k:[n,d+' / CPython WASI'] for k,n,d in [
 ('fleng27','Fleng','Clause matching, dataflow variables and list recursion'),
 ('towel27','Why Does This Towel Smell Different Each Time I Use It','Named stacks, register, conditional loops and character output'),
 ('glammar27','Glammar','Inherited and derived affixes, matching, concatenation and recursive translation'),
 ('starstuff27','Starstuff','Modulo compiler targeting Reset instructions'),
 ('reset27','Reset','Accumulator, arithmetic, conditional jumps and character output')]}
refs=dict(fleng27='www.call-with-current-continuation.org/fleng/MANUAL',glammar27='ftp.funet.fi/pub/languages/glammar/glammar.tar.Z')
for k,pin in [('towel27',103755),('starstuff27',96928),('reset27',121768)]:refs[k]='esolangs.org/w/index.php?oldid='+str(pin)
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sky58027a/main.py',k],tests[k],refs[k])
def start(body):return '-initialization(main).\nmain:-'+body+'.\n'
tests={
 'fleng27':[(start('first("abc",V),write_file(stdout,V,_)')+'first([X|Xs],T):-T=Xs.\n','bc'),(start('write_file(stdout,"one",D),next(D)')+'next([]):-write_file(stdout,"two",_).\n','onetwo'),(start('select(2,V),write_file(stdout,V,_)')+'select(1,V):-V="left".\nselect(2,V):-V="right".\n','right')],
 'towel27':[('make x\npush 3 x\nadd x\nadd x\nprint mem','6'),('make a\npush 65 a\npush 66 a\nletter a\npop a\nletter a','BA'),('make x\npush 0 x\npush 1 x\npush 2 x\npush 4 x\nwhile x\nprint x\npop x\nend','421')],
 'glammar27':[('start(x+"!">):upper case(>"abc",x>).','ABC!'),('start(x+y>):compare(>"prefixA",>"prefixB",x>,y>).','AB'),('start(x>):compute(>"2*(3+1)",x>).','8'),('start(b>):word(>"Z",b>).\nword(>x,x+x>):.','ZZ')],
 'starstuff27':[('AABF','11Rr'),('0123456789',ops[8:]+ops[:8]),('KLLPJ','1RRr'+chr(96))],
 'reset27':[('111EtEr','H'),('111EtErR11111Et1r','He'),('11111111t1rEsrT1','A'+chr(129))]}
bad=dict(fleng27=start('missing(3)'),towel27='make x\npop x',glammar27='start(x>):.',starstuff27='\0',reset27='?')
