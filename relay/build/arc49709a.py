from json import dumps
prefix='import disruptive library com.disruptive.IO.write.delegator.dlIOWriteDelegator;;;\nfinal disruptive class fdcMainDelegator { final immutable void main () { '
def ent(s):return prefix+'write('+dumps(s)+');;; } }\n'
def semi(s):return 'print '+dumps(s).replace(chr(92)+'"',chr(92)+'q')+'\n'
def lw(s):return 'func hello =: lambda.str x: pass: '+dumps(s)+' end end out: func.hello (x) end\n'
def ors(s):return 'p:\nsc Writer;\nWriter.write('+dumps(s)+');\n'
def terra(s):
 assert '”' not in s
 return 't: “'+s+'”\n'
def marz(s):return '→$print('+dumps(s)+');→←\n'
wrap={'ent09':ent,'semi09':semi,'lw09':lw,'ors09':ors,'terra09':terra,'marz09':marz}
labels={
'ent09':['Enterprise™','Main-method classes, loops, conditionals and money arithmetic / Python WASI'],
'semi09':['Semistack','Prefix arithmetic and mutable stack subset / Python WASI'],
'lw09':['LambdaWreck','Lazy named function and selector subset / Python WASI'],
'ors09':['ORS','Scribes, word fields, objects and method subset / Python WASI'],
'terra09':['TerraScript','Bucket variables and torch expressions / Python WASI'],
'marz09':['Marz','Eastward scalar declarations and print subset / Python WASI']}
tests={
'ent09':[(prefix+s+' } }',v) for s,v in [('var Money n = 1;;; while (n < 4) { write(n);;; mutate n++;;; }','123'),('var Money n = 1k;;; if(n % 10 == 0) { write("yes");;; } else { write("no");;; }','yes'),('var Money q = 2;;; mutate q++;;; write(q);;;','3')]],
'semi09':[('push 7 push 6 print multiply __tos __2ttos','42'),('let x "north" print negate x','htron'),('push 8 push 9 pop print modulo __tos 3','2')],
'lw09':[('func Id =: lambda.any a: pass: a end end out: func.Id ("yes") end','yes'),('func choose =: lambda.bool f: lambda.any x: lambda.any y: pass: f(x,y) end end end end out: func.choose(false,missing(),7) end','7'),('func first =: lambda.any a: lambda.any b: pass: a end end end out: func.first(func.first("A","B"),"C") end','A')],
'ors09':[('p: sc W; wo x; x="a"; W.w(x); x="b"; W.w(x);','ab'),('o mouse; wo status; sc voice; f mouse.show(): voice.w(status); p: mouse a; a.status="test"; a.show();','test'),('o cup; wo item; p: cup a; cup b; sc W; a.item="tea"; b.item=a.item; a.item="milk"; W.write(b.item);','tea')],
'terra09':[('ws: sword is 6 lava bucket @ anvil t: sword ut 4','24'),('t: m 10 br 3 s sd 5','8'),('ws: armor is “bronze” endless shimmer bucket @ furnace t: armor','bronze')],
'marz09':[('→$String s = "Hello"; s = s + "!"; $print(s);→←','Hello!'),('→$Number n=0x10; $println(n*3);→←','48\n'),('→$Number a=2; $print(a**3**2);→←','512')]}
bad={'ent09':prefix+'mutate no++;;; } }','semi09':'pop','lw09':'out: func.missing(1) end','ors09':'p: W.write("x");','terra09':'t: missing','marz09':'→$print(unknown);→←'}
def register(reg):
 for k,r in zip(wrap,[139705,157975,191524,152467,192296,69837]):
  reg(k,'python',['-B','/tools/arc49709a/profiles.py',k],tests[k],'esolangs.org/w/index.php?title='+labels[k][0].replace('™','%E2%84%A2')+'&oldid='+str(r))
