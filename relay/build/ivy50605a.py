import json,re
def iin(s):
 # Isolate unmatched parentheses and double quotes from balanced Underload strings.
 marks=[];left=[]
 for m in re.finditer('[()"]',s):
  k=m.start()
  if s[k]=='(':left.append(k)
  elif s[k]==')' and left:left.pop()
  else:marks.append(k)
 marks=sorted(marks+left);out=[];i=0
 for k in marks+[len(s)]:
  if k>i:out.append('.u('+s[i:k]+').S()E')
  if k<len(s):out.append('.{'+str(ord(s[k]))+'}@')
  i=k+1
 return ''.join(out)+'\n'
def und(s):
 assert '"' not in s
 return 'und "'+s+'"\n'
def nql(s):
 return 'data(9,":v);data+(1,"'+s.replace('"','""')+'");\n'
def goedel(s):
 return 'MODULE Echo.\nIMPORT Strings.\nPREDICATE Answer : String.\nAnswer(x) <- x = '+json.dumps(s)+'.\n'
def ruby(s):
 q=re.sub(r'#(?=[{@$])',lambda _:r'\u0023',json.dumps(s))
 return "require 'rubylog'\nextend Rubylog::Context\nX.is("+q+").each { print X }\n"
def liq(s):
 return 'type storage = string\nlet%entry main (parameter : unit) storage =\n  ([], '+json.dumps(s)+')\n'
wrap=dict(liquid05=liq,rubylog=ruby,goedel05=goedel,nql05=nql,undgrau=und,iinwii=iin)
labels={
'liquid05':['liquidity','Pure contract entry point and storage transitions / CPython WASI'],
'rubylog':['Rubylog','Logic variable binding, enumeration and conjunction / CPython WASI'],
'goedel05':['Goedel','Typed string goals, unification and concatenation / CPython WASI'],
'nql05':['Nonsense Query List','Typed table creation, insertion and pattern deletion / CPython WASI'],
'undgrau':['Und grau mann','Quoted output, comments and bounded input commands / CPython WASI'],
'iinwii':['It Is Not What It Is','Stack arithmetic and Underload mode transitions / CPython WASI']}
refs=['github.com/OCamlPro/liquidity/tree/6472808ccf228f28dda0837f10fee5ca26cbce1e','rubygems.org/gems/rubylog/versions/2.1.0','dennisdarland.com/my_sw_projects/goedel/v1_3_27/doc/book.pdf#page=60','esolangs.org/w/index.php?title=Nonsense_Query_List&oldid=33375','esolangs.org/w/index.php?title=Und_grau_mann&oldid=208582','esolangs.org/w/index.php?title=It_Is_Not_What_It_Is&oldid=127288']
l='type storage = int\nlet%entry main (parameter : unit) storage =\n'
r="require 'rubylog'\nextend Rubylog::Context\n"
g=goedel('').split('x = ')[0]
tests={
'liquid05':[(l+' ([], storage + 9)','9'),(l+' let y = 8 in ([], y * 7)','56')],
'rubylog':[(r+'A.in([2,4,6]).and(A.is(4)).each { print A }','4'),(r+'A.in([1,2]).and(B.is(A)).each { print B }','12')],
'goedel05':[(g+'x = "a" ++ "b".','ab'),(g+'y = "GO" & x = y ++ y.','GOGO')],
'nql05':[('a(9);a+(3);a+(7);a-(3);','7'),('t(9,":v);t+(1,"abc");t+(2,"xyz");t-(2,*);','abc')],
'undgrau':[('und grauer "skip"\nund "one"\nund "two"','onetwo'),('und grau ">"\nund [der grau mann]','>'),('und grau mann','0')],
'iinwii':[('.65.*_','30'),('.u(a)(b).*S','ab'),('.u(ab)E.@ @','ab')]}
def register(reg):
 for k,ref in zip(labels,refs):
  reg(k,'python',['-B','/tools/ivy50605a/execute.py',k],tests[k]+[(wrap[k]('e;fg\nxyz\n'),'e;fg\nxyz\n')],ref)
