import re,json
def bug(s):
 return ''.join('DO PRINT THE '+('CHARACTER '+str(ord(t)) if t in ('"','\n','\r') else 'STRING "'+t+'"')+' TO CONSOLE NOW\n' for t in re.findall(r'[^"\r\n]+|["\r\n]',s))
def vo(s):
 return 'LOCAL t AS STRING\nt := '+ ' + '.join('Chr('+str(ord(t))+')' if t in ('"','\n','\r') else '"'+t+'"' for t in re.findall(r'[^"\r\n]+|["\r\n]',s))+'\n?? t\n'
def circle(s):
 assert '\r' not in s and s.endswith('\n')
 return 'Adam MakeVar "X"\nAdam Split "A", "B"\nA SetVar X "'+s[:-1].replace('"','""').replace('\n','\n')+'"\nA Write X\nB Die\n'
def utc(s):
 assert '”' not in s and '“' not in s
 return '然后'.join('输出字符'+str(ord(t)) if t in ('\n','\r') else '输出“'+t+'”' for t in re.findall(r'[^\r\n]+|[\r\n]',s))+'。'
def kh(s):
 assert '\\' not in s
 return '\\'+s+'\\;=\n'
def gy(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1])+'\n'
wrap={'bugmaker':bug,'visualobjects':vo,'circleoflife':circle,'utcplus8':utc,'khyazgaar':kh,'genyris':gy}
spec={
'bugmaker':('Bugmaker','deterministic statements and mandatory reads','esolangs.org/w/index.php?title=Bugmaker&oldid=94582',[
 ('DO SET THE VARIABLE NAMED C = EXACTLY 6 * 7 NOW\nDO PRINT THE CHARACTER C TO CONSOLE NOW\nDO PRINT THE CHARACTER C TO CONSOLE NOW','**'),
 ('DO PRINT THE STRING "Hello world!" TO CONSOLE NOW',''),
 ('DO PRINT THE CHARACTER EXACTLY 34 + 31 TO CONSOLE NOW','A')],'DO SET THE VARIABLE NAMED X = 0 NOW\nDO SET THE VARIABLE NAMED X = 1 NOW'),
'visualobjects':('Visual Objects','typed locals, counted loops and scalar output','rosettacode.org/wiki/Day_of_the_week#Visual_Objects',[
 ('LOCAL i AS DWORD\nFOR i := 3 UPTO 6\n?? AsString(i)\nNEXT i','3456'),
 ('LOCAL x AS STRING\nx := "yes" + Chr(33)\n?? x','yes!'),
 ('LOCAL i AS DWORD\ni := 7 + 8\n?? AsString(i)','15')],'LOCAL x AS DWORD\nx := "abc"'),
'circleoflife':('Circle of Life','two-action lifetimes, arithmetic and splitting','esolangs.org/w/index.php?title=Circle_of_Life&oldid=174377',[
 ('Adam MakeVar "X"\nAdam Split "P", "Q"\nP SetVar X 5\nP IncVar X\nQ Write X\nQ Die','6\n'),
 ('Adam MakeVar "B"\nAdam Sunder',''),
 ('Adam MakeVar "R"\nAdam Split "C", "D"\nC SetVar R 2\nC Add R R R\nD Write R\nD Die','4\n')],'Adam Die\nAdam MakeVar "X"'),
'utcplus8':('UTC+8','pseudonatural arithmetic, counted iteration and sequences','esolangs.org/w/index.php?title=UTC%2B8&oldid=142735',[
 ('重复3次输出循环次数。','012'),('输出6与7的积。','42'),('输出字符65然后输出“bc”。','Abc')],'输出1'),
'khyazgaar':('Хязгаар','linear stack, conversions and arithmetic','esolangs.org/w/index.php?title=%D0%A5%D1%8F%D0%B7%D0%B3%D0%B0%D0%B0%D1%80&oldid=133251',[
 (r'\2\⍵\7\⍵𝄡;=','14'),(r'\red\\blue\<|>;=','red'),(r'\0\⍵!;=','1')],'⑂;='),
'genyris':('Genyris','prefix functions, local bindings and dynamic lookup','rosettacode.org/wiki/Runtime_evaluation/In_an_environment#Genyris',[
 ('var x 3\nprint (* x 14)','42\n'),
 ('def add100() (+ .x 100)\n(dict)\n    var .x 23\n    print (add100)','123\n'),
 ('define text "hi"\nprint text','hi\n')],'print missing')
}
labels={k:[v[0],v[1]+' subset / CPython WASI'] for k,v in spec.items()}
def register(reg):
 for k,(_,_,ref,tests,_) in spec.items():reg(k,'python',['-B','/tools/spire48653a/'+k+'.py'],tests,ref)
