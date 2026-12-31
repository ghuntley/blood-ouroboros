from json import dumps as q
def arg(s):return 'main = proc () returns (string) a: string := '+q(s)+' return a end main\n'
def mach(s):return 'val r = [Body='+q(s)+']; r.Body;'
def brl(s):return '[(define body '+q(s)+') (string-append body "")]'
pre='extern printf ExitProcess\nsect data\n'
mid='\nsect text\ngfunc main\n'
end='\nExitProcess 0\nreturn\n'
def asm(data,outputs):return pre+data+mid+outputs+end
def epl(s):return asm('string msg '+q(s.replace('%','%%')),'printf msg')
start=':userdoc.\n:title.Trial\n:h1.Body\n'
stop=':euserdoc.\n'
def ipf(s):return start+':lines.\n'+s.replace('&','&amp.').replace(':','&colon.')+'\n:elines.\n'+stop
cclass='class Show { proc __Show__(self) {} proc say(self, msg) { println (msg) } }\nx = Show()\n'
def corba(s):
    assert s.endswith('\n')
    return cclass+'x.say('+q(s[:-1])+')\n'
def grok(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and chr(96) not in s and not s[:-1].isdigit()
    return 'lllllj\nlY!}ql0i10`i'+s[:-1]+'`\nkwph\n'
wrap=dict(arg09=arg,mach09=mach,brl09=brl,epl09=epl,ipf09=ipf,corba09=corba,grok09=grok)
labels={
'arg09':['Argus','Scalar procedures, variables and returns / CPython WASI'],
'mach09':['Machiavelli','Record selection and functional updates / CPython WASI'],
'brl09':['BRL','BRL dynamic expressions and bindings / CPython WASI'],
'epl09':['EPL Main','Data symbols, main and formatted calls / CPython WASI'],
'ipf09':['Information Presentation Facility','Topic-body renderer, lists and symbols / CPython WASI'],
'corba09':['CorbaScript','Local class and method dispatcher / CPython WASI'],
'grok09':['Grok','Rectangular wordbox and stack interpreter / C WASI']}
tests={
'arg09':[('f = proc () returns (int) x: int := 9 x := x * 3 return x + 2 end f','29'),('g = proc () returns (string) return "h" || "i" end g','hi'),('x = proc () returns (int) return 2 * (4 + 2) end x','12')],
'mach09':[('val a = [Name="N", Age=5]; modify(a,Age,7).Age;','7'),('[F=[X="inner"]].F.X;','inner'),('val b = [K=42]; val c = modify(b,K,1); b.K;','42')],
'brl09':[('[(define n 7) (* n 6)]','42'),('[(define t "a") (string-append t t "b")]','aab'),('[(+ 5 (- 9 3))]','11')],
'epl09':[(asm('string a "1"\nstring b "2"','printf b\nprintf a'),'21'),(asm('string fmt "[%s]"\nstring a "ok"','printf fmt a'),'[ok]'),(asm('string a "50%%"','printf a'),'50%')],
'ipf09':[(start+':ol.\n:li.apple\n:li.pear\n:eol.\n'+stop,'1. apple\n2. pear'),(start+':p.A&amp.B&colon.\n'+stop,'A&B:'),(start+'.* hide\n:p.A\n:p.B\n'+stop,'A\nB')],
'corba09':[(cclass+'x.say("A") x.say("B")','A\nB\n'),('class Box { proc __Box__(self,v) { println(v) } } b = Box("created")','created\n'),('class Pair { proc __Pair__(self) {} proc rev(self,a,b) { println(b) println(a) } } p = Pair() p.rev("1","2")','2\n1\n')],
'grok09':[('67*zq','42'),('iAB`wwq','AB'),('I65P1+wWq','BA'),(grok('loop\n'),'loop\n')]}
bad=dict(arg09='f = proc () returns (int) return "x" end f',mach09='[A=3].B;',brl09='[(+ k 1)]',epl09=asm('string x "1"','printf y'),ipf09=start+':ol.\n'+stop,corba09=cclass+'x.say()',grok09='10/zq')
refs=['github.com/antlr/grammars-v4/blob/a58b487713d0cbe314ac14bc113aa664c7379083/argus/argus.g4','www.pure.ed.ac.uk/ws/portalfiles/portal/16517321/Polymorphism_and_Type_Inference_in_Database_Programming.pdf#page=13','brl.sourceforge.net/brl_4.html','esolangs.org/w/index.php?title=EPL_Main&oldid=106298','www.bitsavers.org/pdf/ibm/pc/os2/OS2_2.x/IBM_OS2_2.0_Technical_Library_1992/S10G-6262-00_OS2_2.0_Information_Presentation_Facility_Guide_and_Reference_199203.pdf','en.wikipedia.org/w/index.php?title=CorbaScript&oldid=1369245833','esolangs.org/w/index.php?title=Grok&oldid=82680']
def register(reg):
    for k,r in zip(wrap,refs):
        if k=='grok09':reg(k,'spr52009a',[],tests[k],r)
        else:reg(k,'python',['-B','/tools/spr52009a/run.py',k],tests[k],r)
