def surround(left,right):
 def make(s):
  v=Source(left+s+right)
  v.base=getattr(s,'base',s)
  return v
 return make
class Source(str):pass
wrap={'mesa58037':None,
 'valii58037':surround('TYPE /S, "','"'),
 'ebnf58037':surround("start = doc; doc = '","';"),
 'alac58037':surround('document {text {','}}'),
 'sym58037':surround('(?a-a)!','')
}
def surround_all(s):
 for op in reversed(list(wrap.values())):s=op(s)
 return s
def confuse(t):
 import arc53815c
 if not isinstance(t,Source):return arc53815c.confuse(t)
 before,after=surround_all('~').split('~')
 def chars(s):return ''.join('.'+c+'N' for c in s)
 v=arc53815c.confuse(t.base)
 assert v.count('(z')==1 and v.endswith('EzF')
 return chars(before)+v.replace('(z',chars(after)+'(z')
def mesa(s):
 value=Source('Main: PROGRAM IMPORTS IODefs = BEGIN IODefs.WriteString["'+s.replace('\\','\\\\').replace('"','\\042')+'"]; END.')
 value.base=getattr(s,'base',s)
 return value
wrap['mesa58037']=mesa
def program(*instructions):return 'Main: PROGRAM IMPORTS IODefs = BEGIN '+'; '.join(instructions)+'; END.'
data={
'mesa58037':('Mesa','Xerox Mesa modules, declarations, conditions, IODefs.WriteString','www.bitsavers.org/pdf/xerox/mesa/5.0_1979/documentation/CSL_79-3_Mesa_Language_Manual_Version_5.0_Apr79.pdf#page=156',[
(program('IODefs.WriteString["hello"]'),'hello'),
(program('age: INTEGER = 6*7','IF age > 40 THEN IODefs.WriteString["high"] ELSE IODefs.WriteString["low"]'),'high'),
(program('x: STRING = "abc"','IODefs.WriteString[x]','IODefs.WriteString[x]'),'abcabc'),
(program('IODefs.WriteString["\\101\\102"]'),'AB')],program('IODefs.WriteString[missing]')),
'valii58037':('VAL II','Unimation robot controller integer expressions, terminal TYPE, formatting','aprenderly.com/doc/3381687/gu%C3%ADa-val-2-manual-n%C2%B0-1',[
('R=6*(8-1)\nTYPE /S, R','42'),
('TYPE /B,"Now"','\x07Now\r\n'),
('TYPE /S,/X 2,"A",/C1,"B"','  A\r\nB'),
('R=64\nTYPE /S,/O4,R',' 100')],'TYPE /K'),
'ebnf58037':('EBNF','ISO 14977 finite grammar expansion, exceptions and counted repetition','www.cl.cam.ac.uk/~mgk25/iso-14977.pdf',[
('s = "h", ["i"];','h\nhi'),("s = 3 * 'a';",'aaa'),('word = ("tea" | "cake") - "tea";','cake'),
('top = prefix, ("day" | "night"); prefix = "good ";','good day\ngood night')],'s = x;'),
'alac58037':('Alacrity','HData document rendering, scalar handles and crayon mixing','esolangs.org/w/index.php?title=Alacrity&oldid=74344',[
('document {text {Some string}}','Some string'),
('^x number [007] document (text = ^x)','7'),
('^a crayon {#F00} ^b crayon {#00F} crayon.mix {^a ^b 0.5 c} document {text ^c}','#800080'),
('^title string [Morning] document [text ^title]','Morning')],'document {text ^unbound}'),
'sym58037':('SymbolLang','Lexical anonymous functions, application, symbolic return values','esolangs.org/w/index.php?title=SymbolLang&oldid=122925',[
('id=(?a-a)\nid!hi','hi'),
('(?a,b-a!b)!(?x-x),world','world'),
('pick=(?x,y-y)\npick!cat,dog','dog'),
('make=(?x-(?y-x))\nf=make!left\nf!right','left')],'(?a-a)!bob,carol')}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():reg(k,'python',['-B','/tools/sky58037a/guest.py',k],t,ref)
