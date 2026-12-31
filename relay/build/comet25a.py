def cangjie(s):
 import json
 if '${' not in s:return 'main() {\n    print('+json.dumps(s,ensure_ascii=False)+')\n}\n'
 h='#' 
 while '"'+h in s:h+='#'
 return 'main() {\n    print('+h+'"'+s+'"'+h+')\n}\n'
def jess(s):
 return '(printout t "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','" crlf "')+'")\n'
def esi(s):
 assert '<esi:' not in s and '</esi:' not in s
 return '<esi:choose><esi:when test="1 == 1">'+s+'</esi:when><esi:otherwise>missing</esi:otherwise></esi:choose>'
wrap={'cangjie':cangjie,'jess':jess,'edgeincludes':esi}
labels={'cangjie':['Cangjie','Cangjie main, bindings and expressions / Python WASI'],'jess':['Jess','Jess ordered facts and productions / Python WASI'],'edgeincludes':['Edge Side Includes','ESI 1.0 branching and substitution / Python WASI']}
tests={
'cangjie':[('main() {\nlet x: Int64 = 7\nvar y = x * 6\ny = y + 1\nprintln(y)\n}','43\n'),('main() {\nlet s = "test"\nprint(s + "!")\n}','test!'),(cangjie('a"#\\\nb'),'a"#\\\nb')],
'jess':[('(defrule square (number ?x) => (printout t (* ?x ?x) crlf)) (assert (number 7)) (run)','49\n'),('(bind ?n (+ 5 3)) (printout t (str-cat "v=" ?n))','v=8'),(jess('a"\\\nb'),'a"\\\nb')],
'edgeincludes':[("""<esi:choose><esi:when test="5 &lt; 1">no</esi:when><esi:when test="(3 == 3) &amp; (4 != 5)">ok</esi:when></esi:choose>""",'ok'),("""<esi:remove>hidden</esi:remove><esi:vars>$(HTTP_COOKIE{user}|'guest')</esi:vars>""",'guest'),(esi('abc\n'),'abc\n')]}
def register(reg):
 refs={'cangjie':'cjpluk.github.io/learn/12-string/','jess':'www.csie.ntu.edu.tw/~sylee/courses/jess/docs/language.html','edgeincludes':'www.w3.org/TR/esi-lang/'}
 for n in tests:reg(n,'python',['-B','/tools/comet25a/'+n+'.py'],tests[n],refs[n])
