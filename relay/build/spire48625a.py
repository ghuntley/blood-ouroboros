import json
def plis(s):
 assert '"' not in s and '\\' not in s
 return '?"'+s+'".\n'
def atomese(s):
 return '(StringValue '+json.dumps(s).replace(chr(92)+chr(34),chr(92)+'x22;').replace('.',r'\x2e;').replace(':',r'\x3a;').replace('\\n',r'\xa;')+')'
def ny(s):
 assert not any(c in s for c in ('.',':','/;','\\n','\n'))
 return "'0:"+s+'.@0._'
def aug(s):
 return 'module Collect =\nlet lens = [ label "item" . store /[^\\n]*/ ]\nlet items = get lens '+json.dumps(s)+'\n'
def crtl(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"')+'";\n'
def flap(s):
 t=s.replace('\\',r'\x5c').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\x0a')
 return "F.constantB('"+t+"')\n"
wrap={'flapjax':flap,'crtl25':crtl,'augeas':aug,'nyargs':ny,'atomese':atomese,'plis':plis}
labels={'plis':['Plis','Plis read/write and numeric expressions / CPython WASI'],'nyargs':['Nya~rgs','Typed memory, arithmetic and branches / CPython WASI'],'atomese':['Atomese','Evaluated scalar Atomese expression subset / CPython WASI'],'augeas':['Augeas','Get lens and last stored tree value / CPython WASI'],'crtl25':['CRTL','Ground rewrite and concatenation subset / CPython WASI'],'flapjax':['Flapjax','Flapjax reactive behaviors, upstream JavaScript library / QuickJS']}
tests={
'plis':[('x9;?+x33;.','42'),('?"abcd"?+5;7;.','abcd12'),('x12;?+xx.','24')],
'nyargs':[('^0:6.^1:7.*>0:1.@0._','42'),('^0:0.\n+0:1.\n^1:3.>1:0:2.^3:1.?1:0:2:3.@0._','3'),("'0:ab.'1:cd.=0:1.@0._",'abcd')],
'atomese':[('(PlusLink (NumberNode "3") (TimesLink (NumberNode "5") (NumberNode "7")))','38'),('(MinusLink (Number 19) (Number 5))','14'),('(ArityLink (ListLink (Concept "a") (Concept "b")))','2')],
'augeas':[('module Demo =\nlet l = [ key /[a-z]+/ . del /=/ "=" . store /[0-9]+/ ]\nlet t = get l "size=42"','42'),('module Demo =\nlet l = [ label "s" . del /# / "# " . store /[a-z]+/ ]\nlet x = get l "# test"','test')],
'crtl25':[('"foo"->"bar"; "foox";','barx'),('"foo"~"bar";"Q";','foobarQ'),('"XY"->"42";"X"~"Y";','42')],
'flapjax':[('F.constantB(6).liftB(function(x){return x*7;})','42'),('F.liftB(function(a,b){return a+b;},F.constantB("a"),F.constantB("bc"))','abc'),('var r=F.receiverE();var b=r.startsWith(1);r.sendEvent(8);b','8')]}
bad={'plis':'?"bad','atomese':'(Unknown 3)','augeas':'module Bad =\nlet t = get l "abc"','crtl25':'"test"->','nyargs':'@3._','flapjax':'1+1'}
refs={'plis':'esolangs.org/w/index.php?title=Plis&oldid=96896','nyargs':'esolangs.org/w/index.php?title=Nya~rgs&oldid=112264','crtl25':'esolangs.org/w/index.php?title=CRTL&oldid=21353','atomese':'github.com/opencog/atomspace','augeas':'github.com/hercules-team/augeas','flapjax':'github.com/brownplt/flapjax'}
def register(reg):
 for n in labels:
  mode='qjs' if n=='flapjax' else 'python'
  args=['--std','--script','/tools/spire48625a/driver.js'] if mode=='qjs' else ['-B','/tools/spire48625a/'+n+'.py']
  reg(n,mode,args,tests[n],refs[n])
