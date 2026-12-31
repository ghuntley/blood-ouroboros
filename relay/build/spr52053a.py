import json,re
q=lambda s:json.dumps(s,ensure_ascii=False)
def quote(s):return '"'+s.replace('"','""')+'"'
def no(s):
 assert '\n' not in s
 return '1i:'+quote(s)+';'
def isl(s):
 assert s.isascii()
 return 'INTERFACE Relay; TYPE Text = SEQUENCE OF SHORT CHARACTER; CONSTANT result : Text = "'+s.replace('#','##').replace('"','#22').replace('\n','#n')+'";'
def asn(s):
 parts=[quote(v) if not v or v[0]>=' ' else '{0,0,0,'+str(ord(v))+'}' for v in re.split(r'([\x00-\x1f])',s)]
 return 'Relay DEFINITIONS ::= BEGIN\nresult UTF8String ::= {'+','.join(parts)+'}\nEND'
def tw(s):
 assert '"""' not in s and not s.endswith('"')
 return 'title: Relay\n\n<$vars data="""'+s+'"""><$text text=<<data>>/></$vars>'
def xy(s):return q(s)+' .o'
def quel(s):return 'retrieve (result = '+q(s)+')'
def avr(s):
 assert '\x00' not in s
 return '''ldi r30, lo8(msg)
ldi r31, hi8(msg)
next:
elpm r16, Z+
tst r16
breq done
out 12, r16
rjmp next
done:
break
msg:
.asciz '''+q(s)
wrap={'noass53':no,'isl53':isl,'asn53':asn,'tiddler53':tw,'xy53':xy,'quel53':quel,'avr53':avr}
def module(v):return 'Relay DEFINITIONS ::= BEGIN '+v+' END'
def interface(v):return 'INTERFACE Sample; '+v
def wiki(v):return 'title: Sample\n\n'+v
def avcode(v):return v+'\nout 12, r16\nbreak'
spec={
'noass53':('Noassign','Nested index loops, prefix arithmetic and string operator','esolangs.org/w/index.php?title=Noassign&oldid=170238',[
 ('3i:i;','012'),('2i2j:+ij;','0112'),('3i:*i3;:".";','0.3.6.')],':i;'),
'isl53':('ISL','Xerox ILU interface constant compiler and typed aliases','github.com/thinkum-contrib/ilu/blob/503be72ea9ff9ecd26de98162099a39dc5b68245/stubbers/parser/ilu.bison',[
 (interface('TYPE N = INTEGER; CONSTANT value : N = -42;'),'-42'),
 (interface('TYPE T = SEQUENCE OF SHORT CHARACTER; CONSTANT s : T = "#41#42#n";'),'AB\n'),
 (interface('TYPE N = CARDINAL; TYPE Alias = N; CONSTANT k : Alias = 7;'),'7')],interface('CONSTANT n : CARDINAL = -1;')),
'asn53':('ASN.1','X.680 type resolution and character lists','www.itu.int/ITU-T/studygroups/com17/languages/X.680-0207.pdf',[
 (module('x UTF8String ::= {"ab",{0,0,0,67}}'),'abC'),(module('T ::= INTEGER x T ::= 42 y INTEGER ::= x'),'42'),
 (module('x UTF8String ::= "A" y UTF8String ::= {x,"B",x}'),'ABA')],module('x INTEGER ::= "abc"')),
'tiddler53':('tiddler','TiddlyWiki tiddler parser and scoped text widgets','tiddlywiki.com/static/VarsWidget.html',[
 (wiki('<$text text={{!!title}}/>'),'Sample'),(wiki('<$vars a="x"><$vars a="y"><$text text=<<a>>/></$vars><$text text=<<a>>/></$vars>'),'yx'),
 (wiki('<$vars a="1"><$vars a="2" b=<<a>>><$text text=<<b>>/><$text text=<<a>>/></$vars></$vars>'),'12')],wiki('<$vars a="1">')),
'xy53':('XY','NSL concatenative list and integer verbs','nsl.com/k/xy/xy.htm',[
 ('6 7 * .o','42'),('"hello" |: .o','olleh'),('"X" "Y" , #: .o','2')],'1 + .o'),
'quel53':('QUEL','Ingres one-column retrieval with named targets and predicates','en.wikipedia.org/w/index.php?title=QUEL_query_languages&oldid=1388557171',[
 ('retrieve (n = 6 * 7)','42'),('retrieve (ok = "yes") where 2 = 2','yes'),('retrieve (x = 2 + 5) where 1 = 0','')],'retrieve (n = bad)'),
'avr53':('Atmel AVR','24-bit flash model, register arithmetic, branches and port output','sourceware.org/binutils/docs/as/AVR-Opcodes.html',[
 (avcode('ldi r16, 65'),'A'),(avcode('ldi r16, 40\nldi r17, 26\nadd r16, r17'),'B'),
 (avr('Test\n'),'Test\n')],'ldi r1, 42\nbreak')}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in spec.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in spec.items():reg(k,'python',['-B','/tools/spr52053a/'+k+'.py'],tests,ref)
