import json,re
def thot(s):
 assert '©' not in s
 return thotprogram('💦DM💦 THAUGHTY LAUREN\nLAUREN 🍑📧 ©'+s+'©\n🕵 🍑📧 LAUREN')
def thotprogram(body):return '📡JACKING IN📡\n'+body+'\n🇺🇸REPORT UNPATRIOTIC ACTIVITY🇺🇸'
def window(s):
 assert s.endswith('\n')
 return 'Home x:\n'+''.join('SHOW '+line+'\n' for line in s[:-1].split('\n'))+']\nUSER:\nopen Home'
def click(s):
 assert s.endswith('\n')
 cmd=[]
 for x in re.findall(r'[^ \n]+|[ \n]',s[:-1]):
  cmd.append({' ':'string.appendspace','\n':'string.appendlinebreak'}.get(x,'string.append '+x))
 return '\n'.join(cmd+['log',''])
def terror(s):
 assert not s.startswith('###') and '\r' not in s and '\t' not in s
 return json.dumps(s,ensure_ascii=False)[1:-1]+'\n\n[mainT|"@ANY_ERROR"]cmain\n'
def iso(s):return 'print('+json.dumps(s)+', end = "")'
def minus(s):
 return r'\p'+s.replace('\\','\\\\').replace('\n',r'\n').replace('->',r'\>')
wrap={'minusgreater':minus,'isomorphism':iso,'clickclang':click,'window46':window,'thotpatrol':thot,'terror46':terror}
labels={}
controls={}
refs={}
def define(k,l,rev,description,tests):
 labels[k]=[l,description+' subset / CPython WASI']
 controls[k]=tests+[(wrap[k]('Hi\n"\\ ok\n'),'Hi\n"\\ ok\n')]
 refs[k]='esolangs.org/w/index.php?title='+l+'&oldid='+str(rev)
define('minusgreater','MinusGreater',147784,'Ordered rewriting with print actions',[
 ('Z -> A\\px\nA -> B\\py\n.Z','xy'),('a -> b\\p7\nLaaa','777'),('Q -> Q\\p!\n.R','')])
define('isomorphism','Isomorphism',139004,'Typed syntax, number words and successor expressions',[
 ('data a -> int = six\ndata b -> int = succ a\nprint(a * b)','42\n'),('data n -> int = pre ten\nn = n + two\noutput n','11\n'),('print("Hello, world!")','Hello, world!\n')])
define('clickclang','Clickclang',197863,'Clicklang string state, arithmetic and branching',[
 ('set x 6\nsetmulti y x 7\nstring.appendnumber y\nlog','42\n'),('string.append abc\nif string.length>2 1\nstring.appendspace\nstring.appendnumber string.length\nlog','abc 4\n'),('string.append W\nstring.clear\nstring.append X\nlog','X\n')])
define('window46','Window',132086,'Named windows, links, redirection and storage',[
 ('A x:\nLINK B\nSHOW Bye\n]\nB x:\nHello\n]\nUSER:\nopen A','Hello\nBye\n'),('A x:\nSTORE 7 IN B\nREDIRECT B\nSHOW Wrong\n]\nB x:\nGETDATA\n]\nUSER:\nopen A','7\n')])
define('thotpatrol','Thotpatrol',71010,'Approved identifiers, typed variables and operators',[
 (thotprogram('💦DM💦 THOTTY ALEXIS\nALEXIS 🍑📧 ™6™ 👪 ™7™\n🕵 🍑📧 ALEXIS'),'42'),(thotprogram('💦DM💦 THAUGHTY LAUREN\nLAUREN 🍑📧 ©hi© REDACTED ©!©\n🕵 🍑📧 LAUREN'),'hi!')])
define('terror46','TError',129363,'tError named handlers and error-parent stack',[
 ('A\nB\n\n[demo{}T|"A"]cdemo','A'),('red\nblue\n\n[swap/T|"red"C$]cswapcswap','redred'),('bad\n\nT','A fatal error has occurred. bad\n')])
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spire48646a/main.py',k],controls[k],refs[k])
