import json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def life(s):return 'write("'+s.replace('"','""')+'")?'
def noerr(s):
 from ivy50639a import noerr as emit
 return '48*2+,'.join(emit(z)[:-2] for z in s.split('"'))+'|\n'
def escher(s):
 assert '"' not in s
 return ': (ite True "'+s+'" "");'
def cell(n):
 # Short positive-digit TwoStep constructions from zero.
 a,r=divmod(n,9)
 return '*0'+('+9'*(a//9))+('+'+str(a%9) if a%9 else '')+'*9'+('+'+str(r) if r else '')+'[0'
def table(d,k):
 if k=='jlos39':return ''.join(c+'\n' for c in d)
 return d.translate({n:cell(n) for n in range(128)})
class Encoded(str):pass
def step(s):
 assert s.isascii()
 r=Encoded(D.join(table(p,'step39') for p in s.split(D))+'.0')
 r.original=s
 return r
def lse(s):
 assert '"' not in s
 r=Encoded('" '+s+'" ,t')
 if isinstance(s,Encoded):r.original=s.original
 return r
def split(s):
 s=s.original
 row=','.join(json.dumps(cell(i)) for i in range(128))
 return ('void splitc_main(void){char *s='+json.dumps(s)+';char *map[]={'+row+'};if(MYPROC==0){printf("%s","\\\" ");while(*s){printf("%s",map[(unsigned char)*s]);s++;}printf("%s",".0\\\" ,t");}barrier();}')
def jlos(s):
 assert "'" not in s and '\n' not in s and s.isascii()
 return '"\n'+D.join(table(p,'jlos39') for p in s.split(D))+"'"+'\n1\n0\n\\'
def formula(s):
 assert s.startswith('"\n') and s.endswith("'\n1\n0\n\\")
 content=D.join(x[::2] for x in s[2:-7].split(D))
 expr='"'+content.replace('"','""')+'"'
 for c in sorted(set(content+alpha)):
  x='CHAR('+str(ord(c))+')'
  expr='SUBSTITUTE('+expr+';'+x+';'+x+'&CHAR(10))'
 return '=CHAR(34)&CHAR(10)&'+expr+'&CHAR(39)&CHAR(10)&"1"&CHAR(10)&"0"&CHAR(10)&CHAR(92)'
wrap=dict(life39=life,escher39=escher,splitc39=split,step39=step,lse39=lse,oocalc39=formula,jlos39=jlos)
labels={k:[name,profile+' subset / CPython WASI'] for k,name,profile in [
 ('jlos39','JLOS','Vertical strings and stack rotations'),
 ('oocalc39','OOCalc','OpenOffice Calc text formulas and arithmetic'),
 ('step39','TwoStep','Byte memory and two-character instructions'),
 ('lse39','LSE64','Counted strings and integer stack definitions'),
 ('splitc39','Split-C','Four-processor SPMD, barriers and local loops'),
 ('escher39','Escher','Typed ground query reduction'),
 ('life39','LIFE','Wild LIFE string functions and unification')]}
def col(t):return '\n'.join(t)
def spmd(x):return 'void splitc_main(void){'+x+'}'
cases={
'life39':[('write(substr("abcde",2,2)),nl?','bc\n'),('S=strcon("Hello","!"),write(strlen(S)+3)?','9'),(life('x"y'),'x"y')],
'escher39':[(': (add 5 (mul 6 7));','47'),(': (ite (== 3 (sub 4 1)) "yes" "no");','yes'),(escher('abc'),'abc')],
'lse39':[('6 7 * , nl','42\n'),('multiply : *\n3 9 multiply ,','27'),('" Hello world" @ ,','11'),(lse('abc'),'abc')],
'step39':[('*0+6*7[0.0','*'),('+7*9+2>5[0.0','A'),('+7*9+2<4[0+1[0.0','B'),(step('Hi!'),'Hi!')],
'splitc39':[(spmd('if(MYPROC==0){printf("%d",PROCS*9);}barrier();'),'36'),(spmd('barrier();if(MYPROC==3){printf("%c",MYPROC+63);}'),'B'),(spmd('char *p="ABA";char *map[]={"x"};if(MYPROC==1){printf("%s","hi");}'),'hi'),(split(lse(step('Hi'))),lse(step('Hi')))],
'oocalc39':[('=LEN("abc")+8','11'),('=SUBSTITUTE("abca";"a";CHAR(90))&"!"','ZbcZ!'),('=CONCATENATE("one";"two")','onetwo'),(formula(jlos('a"B')) ,jlos('a"B'))],
'jlos39':[(col('"A\'1"B\'1=0\\'),'A'),(col('"A\'1"B\'130\\'),'A'),(col('"A\'1"B\'1"C\'1'+chr(96)+'0\\'),'B'),(jlos('Hello!'),'Hello!')]}
bad=dict(life39='X=3,X=4?',escher39=': (ite 1 2 3);',lse39='*',step39='+',splitc39=spmd('if(MYPROC==1){barrier();}'),oocalc39='=CHAR(0)',jlos39=col('30'))
def register(reg):
 refs=dict(life39='dennisdarland.com/my_sw_projects/Life/handbook.pdf',escher39='users.cecs.anu.edu.au/~kee/Escher/Escher.tgz',lse39='rosettacode.org/wiki/Arithmetic/Integer?oldid=419820#LSE64',step39='esolangs.org/w/index.php?title=TwoStep&oldid=104067',splitc39='www.cs.cmu.edu/~seth/papers/culler-sc93.pdf',oocalc39='wiki.openoffice.org/w/index.php?title=Documentation/How_Tos/Calc:_SUBSTITUTE_function&oldid=260114',jlos39='esolangs.org/w/index.php?title=JLOS&oldid=157201')
 for k in labels:reg(k,'python',['-B','/tools/spr52039a/'+k+'.py'],cases[k],refs[k])
