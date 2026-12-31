import json
def raven(s):return json.dumps(s)+' "%s" print'
def eyes(s):
 assert '\n' not in s and 'ಠ' not in s
 return 'ಠ'+s+'ಠ\n'
def poison(s):
 assert s.endswith('\n')
 return 'p('+json.dumps(s[:-1]).replace('{',r'\u007b').replace('}',r'\u007d').replace('%',r'\u0025')+')\n'
def lamb(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert s.startswith('p(') and '{' not in s and '}' not in s and ':name37' not in s
 return '{{lambda {:name37} :name37'+s[1:]+'} p}\n'
def smx(s):
 assert s.endswith('\n')
 s=s[:-1]
 assert '%' not in s and '\n' not in s
 return '%set(item,"'+s.replace('\\','\\\\').replace('"','\\"')+'")%item%\n'
def jabaco(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'Public Sub main(ByJava args() As String)\nMsgBox ("'+s[:-1].replace('"','""')+'")\nEnd Sub\n'
wrap={'jabaco37':jabaco,'smx37':smx,'lambtalk37':lamb,'poison37':poison,'eyes37':eyes,'raven37':raven}
data={
'jabaco37':('Jabaco','JVM-style entry point and scalar expressions','codeaholic.blogspot.com/2009/10/',[
('Public Sub main(ByJava args() As String)\nDim a As Integer\na = 6 * 7\nMsgBox (a)\nEnd Sub','42\n'),
('Public Sub main(ByJava args() As String)\nDim x As String\nx = "red"\nMsgBox (x & "wood")\nEnd Sub','redwood\n'),
('Public Sub main(ByJava args() As String)\nMsgBox (2 + 3 * 5)\nEnd Sub','17\n')],'Public Sub main(ByJava args() As String)\nMsgBox (z)\nEnd Sub'),
'smx37':('SMX','Server Macro Expansion variables and nested logic','www.seomastering.com/wiki/SMX_%28computer_language%29',[
('%set(name,World)Hello %name%!','Hello World!'),
('%abs(-15)','15'),
('%set(v,7)%if(%equ(%v%,7),yes,no)','yes'),
('%nil(quiet)%if(%equ(1,2),y,n)','n')],'%abs(missing)'),
'lambtalk37':('Lambdatalk','Lambda abstraction, application and definitions','rosettacode.org/wiki/Category:Lambdatalk?oldid=278559',[
('{{lambda {:a :b} :b :a} Hello World}','World Hello'),
('{def double {lambda {:t} {* 2 :t}}} {double 21}','double 42'),
('{+ 2 {* 4 3}}','14'),
('{def hi Hello World} {hi}','hi Hello World')],'{+ 3'),
'poison37':('Poison','Poison 1.1 calculator and terminal primitives','esolangs.org/w/index.php?title=Poison&oldid=73440',[
('math(6,7,"*")','42\n'),('sq(144)','12.0\n'),('math(3,4,"**")','81\n'),('p("ok")','ok\n')],'math(3,2,"$")'),
'eyes37':('ಠ ಠ','Two-ended stack, split and join','esolangs.org/w/index.php?title=%E0%B2%A0_%E0%B2%A0&oldid=96936',[
('ಠ6ಠ\nಠ7ಠ\nಠ*ಠ','42'),('ಠa,b,cಠ\nಠ^,ಠ\nಠ(ಠ\nಠ!-ಠ','b-c-a'),('ಠ1ಠ\nಠ2ಠ\nಠ>ಠ','1'),('ಠ12ಠ\nಠ6ಠ\nಠ-ಠ','6')],'ಠ+ಠ'),
'raven37':('Raven','Postfix arithmetic, variables and formatted output','rosettacode.org/wiki/Arithmetic/Integer?oldid=419820',[
('6 as a 7 a * "%d" print','42'),('10 4 - 2 * "%d" print','12'),('9 4 % "rest %d" print','rest 1'),('"Hi" "%s" print','Hi')],'+')
}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():
  reg(k,'python',['-B','/tools/arc49737a/guest.py',k],t,ref)
