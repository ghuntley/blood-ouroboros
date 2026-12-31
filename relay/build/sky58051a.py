import json,re
def mm(s):
 assert re.fullmatch(r'[^\s()";.]+',s)
 return '('+s+'.). answer. SET answer'
def fm(s):
 assert s.isascii()
 return '[text:'+re.sub(r'[\s()";.%\[\]\\]',lambda a:'%%%02X'%ord(a[0]),s)+'][transcribe:0]'
def rec(s):
 return 'SET SPACE OFF\n?? '+','.join('CHR('+str(ord(x))+')' if j%2 else "'"+x+"'" for j,x in enumerate(re.split("(['\\r\\n])",s)) if x)+'\n'
def lot(vals,body):
 return ('specification Program [PRINT] : noexit\nlibrary X_BOOLEAN, X_NATURAL, X_CHARACTER, X_STRING endlib\n'
         'type Words is STRING\nopns '+'\n'.join(name+' (*! implementedby C'+name+' *) : -> STRING' for name in vals)+
         '\nendtype\nbehaviour\n'+body+'\nendspec\n%% program.t\n#define CAESAR_ADT_EXPERT_T 4.6\n'+
         ''.join('#include "X_'+x+'.h"\n' for x in ('BOOLEAN','NATURAL','CHARACTER','STRING'))+
         '%% program.f\n#define CAESAR_ADT_EXPERT_F 4.6\n'+''.join('#define C'+k+'() '+json.dumps(v)+'\n' for k,v in vals.items()))
def rs(body):
 return '#pragma version(1)\n#pragma rs java_package_name(org.relay)\nvoid send(void) {\n'+body+'\n}\n'
def send(s):
 return rs('char buf[] = '+json.dumps(s)+';\nrsSendToClientBlocking(1, buf, sizeof(buf)-1);')
wrap={'mmod51':mm,'fmj51':fm,'recital51':rec,'lotos51':lambda s:lot({'Message':s},'PRINT !Message; stop'),'rsmsg51':send}
defs={
 'mmod51':('(min)mod','Instruction indirection and final data-stack symbol','github.com/Peter919/min-mod/tree/649bd93fe94b7fa88fda41a3666cd2ef89887bc0'),
 'fmj51':('fmj','Full Metal Jacket graphical dataflow and transcript','www.fmjlang.co.uk/fmj/tutorials/FirstSteps.html'),
 'recital51':('Recital','Recital scripting, character expressions and output','www.recitalsoftware.com/wiki/index.php?title=%3F%3F&oldid=15930'),
 'lotos51':('LOTOS','CADP string bindings, gates and processes','cadp.inria.fr/faq.html#sectionC.14.21'),
 'rsmsg51':('RenderScript','Android RenderScript invokables and message queue','developer.android.com/guide/topics/renderscript/reference/rs_io')}
labels={n:[name,desc+' subset / CPython WASI'] for n,(name,desc,_) in defs.items()}
tests={
 'mmod51':[('Keep. Drop. (). IF','Keep'),('(inside.). f. SET f','inside'),('B. C. (x). IF','C')],
 'fmj51':[('[number:2][number:5][*:0,1][transcribe:2]','10.0'),('[sqrt:1][number:81][transcribe:0]','9.0'),('[number:3][number:2][+:0,1][transcribe:2]','5.0')],
 'recital51':[('SET SPACE ON\n?? "A","B"','A B'),('a = 4*16\n?? CHR(a+1)','A'),('SET SPACE OFF\n?? "Red",CHR(33)\n? "Blue"','Red!\r\nBlue')],
 'lotos51':[(lot({'A':'a','B':'b'},'PRINT !B; PRINT !A; stop'),'ba'),(lot({'Red':'R'},'i; P[PRINT] where process P[out] : noexit := out !Red; stop endproc'),'R'),(lot({'X':'bad'},'i; stop'),'')],
 'rsmsg51':[(rs('char msg[]="abcdef"; rsSendToClientBlocking(3,msg,2+1);'),'abc'),(rs('char x[]="yellow"; x[0]=109; rsSendToClientBlocking(7,x,sizeof(x)-1);'),'mellow'),(rs('int n=2*2; char a[]="POST"; rsSendToClientBlocking(2,a,n); rsSendToClientBlocking(3,a,1);'),'POSTP')]}
bad={'mmod51':'unbound','fmj51':'[sqrt:0]','recital51':'?? missing','lotos51':lot({'A':'a'},'PRINT !B; stop'),'rsmsg51':rs('char a[]="a"; rsSendToClientBlocking(1,a,9);')}
def register(reg):
 for n,(_,_,url) in defs.items():
  s='Ab+9!?' if n=='mmod51' else 'Ab+9!? "[\\]"\' ;\n'
  reg(n,'python',['-B','/tools/sky58051a/main.py',n],tests[n]+[(wrap[n](s),s)],url)
