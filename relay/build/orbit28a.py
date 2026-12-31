import json
def elymas(s):
 assert s.isascii() and s.count('__INSERT_TABLE__')==1
 def emit(x):return '[ '+' '.join(str(n) for n in x.encode())+' ] str .fromArray sys .out .writeall '
 x,y=s.split('__INSERT_TABLE__')
 return emit(x)+'/__INSERT_TABLE__ sys .out .writeall '+emit(y)+'\n'
def stan(s):
 assert s.endswith('\n') and '"' not in s
 return 'transformed data { print("'+s[:-1]+'"); }\n'
def main(t):
 return 'class Start { function : Main(args : String[]) ~ Nil { '+t+' } }\n'
def objeck(s):
 assert s.endswith('\n') and '{$' not in s
 return main(json.dumps(s[:-1])+'->PrintLine();')
wrap={'objeck':objeck,'stan':stan,'elymas':elymas}
labels={'objeck':['Objeck','Main method and scalar operations / Python WASI'],'elymas':['elymas','Stack, functions and byte strings / Python WASI'],'stan':['Stan','Transformed data, integer loops and print / Python WASI']}
cases={
'objeck':[(main('n := 0; for(i := 1; i < 7; i += 1;) { n += i; } n->PrintLine();'),'21\n'),(main('x := 13->Min(3); (14*x)->PrintLine();'),'42\n'),(main('name := "Jane"; "Hello {$name}"->PrintLine(); name->Size()->PrintLine();'),'Hello Jane\n4\n')],
'elymas':[('6 7 mul 42 eq /good /bad ? sys .out .writeall','good'),('{ 1 add } /inc deffst [ 64 inc 65 inc 10 ] str .fromArray sys .out .writeall','AB\n'),('2 ==x { x mul } ==twice [ 36 twice * 105 ] str .fromArray "!" cat sys .out .writeall','Hi!')],
'stan':[('transformed data { int n=0; for (k in 1:6) { n += k; } print("sum=",n); }','sum=21\n'),('transformed data { for(i in 1:3) { print(i," squared = ",i*i); } }','1 squared = 1\n2 squared = 4\n3 squared = 9\n'),('transformed data { int x=5; if (x>3) { print(x+3*4); } else { print(0); } }','17\n')]}
refs={'elymas':'github.com/Drahflow/Elymas/tree/c1088000267d70f98cceeef83be052bd1e796ceb','objeck':'www.objeck.org/getting_started.html','stan':'mc-stan.org/docs/reference-manual/statements.html'}
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/orbit28a/'+n+'.py'],cases[n],refs[n])
