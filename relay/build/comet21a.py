import json
def veditmacro(s):
 # Split before escaped characters to avoid the macro's newline substitution.
 import re
 parts=[]
 for t in re.findall(r'[^"\\\n\r\t]+|.',s,re.S):
  if t in ('"','\\','\n','\r','\t'):parts.append('Type_Char('+str(ord(t))+')')
  else:parts.append('Message("'+t+'")')
 return ' '.join(parts)+'\n'
def service(code):return 'from console import Console\nservice Main { embed Console as Console main { '+code+' } }\n'
def jolie(s):return service('print@Console('+json.dumps(s)+')()')
def procedure(code):return 'Function Main()\n'+code+'\nEnd\n'
def igorpro(s):return procedure('String msg = '+json.dumps(s)+'\nprintf "%s", msg')
wrap={'igorpro':igorpro,'jolie':jolie,'veditmacro':veditmacro}
labels={'igorpro':['IGOR Pro','Procedures, scalar variables and formatted history output / CPython WASI'],'jolie':['Jolie','Console service and sequential process subset / CPython WASI'],'veditmacro':['Vedit macro language','Numeric registers, loops and display commands / CPython WASI']}
cases={
'jolie':[(service('n = 0; for(i = 1, i <= 6, i++) { n = n+i }; println@Console(n)()'),'21\n'),(service('x = 7; if(x > 5) { print@Console("hi")() } else { print@Console("no")() }'),'hi'),(service('x=3; while(x>0){print@Console(x)(); x=x-1}'),'321'),(jolie('A\\B"\n'),'A\\B"\n')],
'igorpro':[(procedure('Variable i, x = 0\nfor(i=1;i<=6;i+=1)\nx += i\nendfor\nprintf "sum=%d",x'),'sum=21'),(procedure('String name = "a" + "bc"\nprintf "%s %03d",name,6*7'),'abc 042'),(procedure('Variable j=1\ndo\nprintf "%d",j\nj+=1\nwhile(j<4)'),'123'),(igorpro('A%\\B"\n'),'A%\\B"\n')],
'veditmacro':[('#1=64 while (#1 < 67) { #1++ Type_Char(#1) }','ABC'),('for (#2=1; #2<=3; #2++) { Num_Type(#2*7,NOCR) Message("|") }','7|14|21|'),('for (#1=1; #1<=3; #1++) { for (#2=1; #2<=#1; #2++) { Type_Char(42) } Type_Newline }','*\n**\n***\n'),(veditmacro('a"b\\n\n'),'a"b\\n\n')]}
refs={'igorpro':'docs.wavemetrics.com/igorpro/commands/printf','jolie':'docs.jolie-lang.org/v1.12.x/language-tools-and-standard-library/basics/composing-statements/index.html','veditmacro':'www.vedit.com/downloads/vplus60.pdf'}
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/comet21a/run.py',n],cases[n],refs[n])
