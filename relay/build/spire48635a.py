import json
def lines(s):
 assert s.endswith('\n') and '\r' not in s
 return s[:-1].split('\n')
def oxy(s):
 return ''.join('print "'+l.replace('"','""')+'"\n' for l in lines(s))
def maude(s):
 return 'fmod SEND is\nprotecting STRING .\nop data : -> String .\neq data = '+json.dumps(s)+' .\nendfm\nred data .\n'
def bait(s):
 return "fun main() {\nprint('"+s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')+"')\n}\n"
def uberbody(body):
 return 'Ubercode 1 class Hello\npublic function main()\ncode\n'+body+'\nend function\nend class\n'
def uber(s):
 return uberbody('\n'.join('call Msgbox("Text", "'+t.replace('"','""')+'")' for t in lines(s)))
def fake(s):
 (t,)=lines(s)
 assert t and not any(x.isspace() for x in t)
 import teamrustnx
 v=teamrustnx.Source('print '+t+'\n')
 v.target=s.target
 return v
def aiv(s):
 assert '»' not in s and '«' not in s
 return 'display« '+s+' »\n'
wrap={'oxygenbasic':oxy,'maude':maude,'bait':bait,'ubercode':uber,'fakescript':fake,'aiv35':aiv}
labels={
 'oxygenbasic':['OxygenBasic','Console Basic scalar variables and counted loops / Python WASI'],
 'maude':['Maude','Ground equational rewriting and string reductions / Python WASI'],
 'bait':['Bait','Bait main, scalar bindings and counted loops / Python WASI'],
 'ubercode':['Ubercode','Ubercode main, contract-checked conversion and message text / Python WASI'],
 'fakescript':['FakeScript','Viba label/goto/equality commands / Python WASI'],
 'aiv35':['AIV','French-quote display, arithmetic counters and equality / Python WASI']}
refs=dict(zip(wrap,['rosettacode.org/wiki/Category:OxygenBasic','rosettacode.org/wiki/Category:Maude','github.com/bait-lang/rosetta-bait','en.wikipedia.org/w/index.php?title=Ubercode&oldid=1248515002','esolangs.org/w/index.php?title=FakeScript&oldid=163531','esolangs.org/w/index.php?title=AIV&oldid=65121']))
def module(e):
 return 'fmod CALC is\nprotecting NAT .\nop n : -> Nat .\neq n = '+e+' .\nendfm\nred n .\n'
def main(s):
 return 'fun main() {\n'+s+'\n}\n'
def contract(arg):
 return uberbody('call Msgbox("Number", "result=" + IntToStr("'+arg+'"))').replace('public function','function IntToStr(in mystr:string[*] out value:integer)\nprecond IsDigitStr(mystr)\ncode\ncall Val(mystr, value)\nend function\npublic function')
def loop(end):
 return main('for i := 1; i <= '+str(end)+'; i += 1 {\nprint(i)\n}')
controls={
'oxygenbasic':[('int x = 6\nprint x * 7','42\n'),('int n\nfor n = 2 to 4\nprint n\nnext','2\n3\n4\n'),(oxy('"a"\nb\n'),'"a"\nb\n')],
'maude':[(module('6 * 7'),'42'),(module('6 + 5'),'11'),(maude('hello\n'),'hello\n')],
'bait':[(loop(3),'123'),(main('x := 9\nprintln(x + 5)'),'14\n'),(bait("t'\\\n"),"t'\\\n")],
'ubercode':[(contract('007'),'result=7\n'),(contract('52'),'result=52\n'),(uberbody('call Msgbox("A", "a" + "b")'),'ab\n')],
'fakescript':[('if x x OK stop !label OK print ok','ok\n'),('goto T print no !label T print yes stop','yes\n'),('if x X done print 0 !label done stop','0\n')],
'aiv35':[('svar« x=3 » svar« y=7 » count« z=x + y » display« %z%! »','10!'),('svar« a=X » when« %a%==X echo matched »','matched'),('display« x » display« y »','xy')]}
bad={'oxygenbasic':'print nope','maude':module('q * 2'),'bait':main('print(u)'),'ubercode':contract('xx'),'fakescript':'goto missing','aiv35':'count« y=x + x »'}
def register(reg):
 for k in wrap:reg(k,'python',['-B','/tools/spire48635a/'+k+'.py'],controls[k],refs[k])
def mommy(s):
 import teamjshb
 t=teamjshb.mommy_gocat(s)
 assert t.count(r'catsays: \x22')==1
 return t.replace(r'catsays: \x22',r'catsays: \x22print ')
