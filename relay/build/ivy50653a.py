import json
q=lambda s: json.dumps(s,ensure_ascii=False)
def dodo(s):
 assert s.endswith('\n')
 return 'println('+q(s[:-1])+') ->\nexit()\n'
def kerml(s):
 return '"" + '+q(s)
def hp(s):
 assert '\x03' not in s and s.isascii()
 return 'IN;LB'+s+'\x03'
def heb(s):
 assert '’' not in s
 return 'דתפת’'+s.replace('\n','’')+'’ת'
def lege(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"')+'".'
wrap=dict(dodo053=dodo,kerml53=kerml,hpgl253=hp,hebrew53=heb,lege53=lege)
spec={
'dodo053':('Dodo0','Clojure primitives and sequential continuation bindings','rosettacode.org/wiki/Loops/For?oldid=423504#dodo0',[
 ("'inc'(41) -> x\nprintln(x) ->\nexit()","42\n"),
 ("""'str'("a", "bc") -> x
'count'(x) -> y
println(y) ->
exit()""","3\n"),
 ("""'nth'("abcd", 2) -> x
println(x) ->
exit()""","c\n")],"println(x) ->\nexit()"),
'hebrew53':('Hebrew','Typed literals, Hebrew numerals and string mutation','esolangs.org/w/index.php?title=Hebrew&oldid=159808',[
 ('אxעאxאפא’מב’אדאx','42'),
 ('תxעתxתפת’cba’תלתxדתx','abc'),
 ('תyעתyתפת’abcd’תרתyדתy','ab')],'דתz'),
'hpgl253':('HP-GL/2','Plotter label stream, buffer and terminator modes','www.isoplotec.co.jp/HPGL/eHPGL.htm#-DT(Define%20Terminator)',[
 ('IN;DT!,0;LBHello!','Hello!'),('DT%,1;BLOK%PB;PB;','OKOK'),('DT?,1;LByes?DT;LB.\x03','yes.')],'IN;LBunterminated'),
'kerml53':('KerML','Kernel Function Library scalar expressions','github.com/Systems-Modeling/SysML-v2-Release/blob/15e8a465123a86a928d0021febdcaddcd8294679/sysml.library/Kernel%20Libraries/Kernel%20Function%20Library/StringFunctions.kerml',[
 ('"foo" + "bar"','foobar'),('StringFunctions::Length("xyz")','3'),('("a"+"z") < "b"','true')],'"bad"+3'),
'lege53':('Literally every golflang ever/Esopage','Palindrome, character and stack operations','esolangs.org/w/index.php?title=Literally_every_golflang_ever/Esopage&oldid=191859',[
 ('"racecar"P+.','2'),('"abc"P.','0'),("'X'Y%..","XY")],'..')}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in spec.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in spec.items():reg(k,'python',['-B','/tools/ivy50653a/'+k+'.py'],tests,ref)
