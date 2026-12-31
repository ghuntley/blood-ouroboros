import json
def line(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return s[:-1]
def gdl(s):
 assert chr(96) not in s
 return 'PRINT '+chr(96)+line(s)+chr(96)+'\n'
def loglan(s):
 assert '"' not in s
 return 'program r;begin writeln("'+line(s)+'") end\n'
def tempest(s):
 def quote(t):
  return "'"+t.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'").replace('"',chr(92)+'x22')+"'"
 body=line(s)
 # Short segments reduce nested quote expansion in Fhidwfe.
 chunks=[body[i:i+8] for i in range(0,min(len(body),24),8)]
 if len(body)>24:chunks.append(body[24:25])
 if len(body)>25:chunks.append(body[25:])
 return 'print('+'+'.join(map(quote,chunks))+')'+chr(10)
def sb(s):
 return '"'+line(s).replace('"','" \'"& "')+'"'+('' if '"' not in s else '&'*s.count('"'))+'\n'
def ty(s):
 body=line(s)
 return ':- string_append('+json.dumps(body[:1])+','+json.dumps(body[1:])+',?result).\n'
def cake(s):
 return 'cached get ~/:n { res.write('+json.dumps(s)+'); res.end(); }\n'
wrap=dict(gdl18=gdl,loglan82=loglan,tempestissimo=tempest,sb18=sb,tyruba=ty,cherrycake=cake)
labels={
'sb18':['Sb','Finite stack and memory subset, final value display / CPython WASI'],
'tyruba':['TyRuBa','Single-column queries, ground facts, builtin relations / CPython WASI'],
'loglan82':['Loglan82','Block, integer variables and scalar I/O / CPython WASI'],
'gdl18':['Geometric Description Language','GDL report output and counted loops / CPython WASI'],
'tempestissimo':['Tempestissimo','Arrow bindings and scalar expressions / CPython WASI'],
'cherrycake':['Cherrycake','GET body, integer arithmetic and response capture / CPython WASI']}
refs={'sb18':'esolangs.org/w/index.php?title=Sb&oldid=185775','tyruba':'github.com/kdvolder/tyRuBa/tree/6ba3887dcfe22260490c94e85acd7cb560b96b96','loglan82':'rosettacode.org/wiki/Hello_world/Text?oldid=423581#Loglan82','gdl18':'gdl.graphisoft.com/reference-guide/output-in-an-alert-box-or-report-window/','tempestissimo':'esolangs.org/w/index.php?title=Tempestissimo&oldid=205307','cherrycake':'rosettacode.org/wiki/FizzBuzz?oldid=423503#Cherrycake'}
controls={
'sb18':[('6 7*','42\n'),('"abcd"2@','c\n'),('0 4(0):*','16\n'),('"Hello, world!"','Hello, world!\n')],
'tyruba':[(':- sum(2,5,?n).','7\n'),(':- string_append("red","fox",?z).','redfox\n'),('f(1,3). f(2,4). :- f(2,?a),mul(?a,3,12).','4\n')],
'loglan82':[('program hello; begin writeln("Hello, World!") end','Hello, World!\n'),('program p; var x:integer; begin x:=7; writeln(x*6) end','42\n'),('program test; begin write("v="); writeln((8-3)*2) end','v=10\n')],
'gdl18':[('FOR i=1 TO 5 STEP 2\nPRINT i\nNEXT i','1\n3\n5\n'),('a=5\nPRINT 2*a+3','13\n'),('PRINT "one"+"two"','onetwo\n')],
'tempestissimo':[('let a <- 2\na += 7\nprint(a*3)','27\n'),('const s <- "code"; print(len(s))','4\n'),("print('a'+'b')",'ab\n')],
'cherrycake':[('cached get ~/:n { int x = 8; res.write(x*4); res.end(); }','32'),('cached get ~/:n { for (i in range(3)) {res.write(i+"!");} res.end(); }','0!1!2!'),('cached get ~/:n {res.write("abc");res.write(5%3);res.end();}','abc2')]}
bad={'sb18':'3*','tyruba':':- missing(?x).','loglan82':'program t; begin writeln(x) end','tempestissimo':'const x <- 1; x <- 2','gdl18':'FOR i=1 TO 3\nPRINT i\nNEXT j','cherrycake':'cached get ~/:n {res.write(42);}'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc49718a/run.py',k],controls[k],refs[k])
