import json
D='__INSERT_TABLE__'
class Framed(str):pass
def zec(s):
 return '('+''.join(('/'+c if c in '/(),<>|' else c) for c in s)+')'
def code(c):
 return '`'+''.join(str(i) for i in range(8) if ord(c)&(1<<i))+'"'
def symcode(s):return s.translate({i:code(chr(i)) for i in range(128)})
def sym(s):
 assert s.isascii()
 r=Framed(D.join(map(symcode,s.split(D))));r.orig=s
 return r
def gu(s):return s.translate({i:':'+chr(i)+'"' for i in range(128)})
def gul(s):
 r=Framed(D.join(map(gu,s.split(D)))+'!\n');r.orig=s.orig
 return r
def pig(s):
 # Tag each byte, expand to bit instructions, then emit the register program.
 def lit(t):return "'"+t.replace(chr(92),chr(92)*2).replace("'","\\'").replace('\n','\\n').replace('\r','\\r')+"'"
 data=s.orig
 assert '\t' not in data and '\r' not in data
 marker=next(x for x in ('qPx','qPy','qPz','qPn','qPw') if x not in data)
 base="REPLACE("+lit(data.replace("'",marker))+", '"+marker+"', "+lit("'")+")"
 expr="REPLACE("+base+", '(?s)(.)', 'jx$1')"
 for c in sorted(set(data.replace(D,'')+'0123456789abcdefX'),key=lambda c:(c in '0123456789abcdefX',c)):
  expr='REPLACE('+expr+', '+lit('jx'+('\\' if c in r'\.^$*+?{}[]|()' else '')+c)+', '+lit(code(c)[:-1]+'Q')+')'
 expr="REPLACE("+expr+", 'Q', '"+chr(34)+"')"
 return "R = LOAD 'unit' AS (dummy:chararray);\nS = FOREACH R GENERATE CONCAT(REPLACE("+expr+", '(.)', ':$1\"'), '!');\nSTORE S INTO 'stdout' USING PigStorage();\n"
def gql(s):
 return '{ text(value:'+json.dumps(s)+') }\n'
def duck(s):return 'import core.containers.*;\nfun main() -> i64 = {\n print('+json.dumps(s)+');\n return 0;\n} \n'
wrap={'duck29':duck,'gql29':gql,'pig29':pig,'gul29':gul,'sym29':sym,'zec29':zec}
labels={
 'duck29':['Duckling','Single-function Duckling state and expression interpreter / CPython WASI'],
 'gql29':['GraphQL','Scalar query and directive engine over an in-memory text schema / CPython WASI'],
 'pig29':['Apache Pig latin','Single-row Pig Latin relational evaluator with string transforms / CPython WASI'],
 'gul29':['GuLang','Ten-register arithmetic and address interpreter / CPython WASI'],
 'sym29':['Symblicity','Forward execution, 8-bit banks and conditional skips / CPython WASI'],
 'zec29':['ZecZec','Output and control-shift machine for >|<>|< / CPython WASI']}
def program(body):return 'fun main() -> i64 = { '+body+' return 0; }\n'
def query(f):return "A = LOAD 'unit' AS (x:chararray); B = FOREACH A GENERATE "+f+"; STORE B INTO 'stdout';"
tests={
'duck29':[(program('var x: i64 = 3; x = x * 4 + 1; print(x.toString());'),'13'),(program('let a = "one".toString(); let b = "two".toString(); print(&a ++ (&b));'),'onetwo'),(duck('a\nb'),'a\nb')],
'gql29':[('query Foo { a:upper(value:"tea") b:length(value:"cider") }','TEA5'),('{ reverse(value:"time") @skip(if:true) __typename }','Query'),('{ abc:reverse(value:"xyz") @include(if:true) }','zyx')],
'pig29':[(query("CONCAT(UPPER(x),'!')"),'ONE!\n'),(query("REPLACE('1984', '(.)', '$1-')"),'1-9-8-4-\n'),(query("LOWER(TRIM(' TEST  '))"),'test\n')],
'gul29':[("`16`27`0*12'",'42'),(':X"=\'','X4'),("`14`22`0-12'",'2')],
'sym29':[('36"589"38""01"3567"34"01"999"9999"6789"','HelloWorld!'),('3:2*;:,','32'),('=16,','64')],
'zec29':[('(a), 1>, (b), (c)','ac'),('(Hello/, world!), >>, (skip)','Hello, world!'),('(a<*->), (b<-*>)','b')]}
def register(reg):
 for k,(name,_) in labels.items():
  ref={'duck29':'github.com/ducktype-org/duckling/tree/d4b9bbda8094413e5292b36da2f4693811c63c3e','gql29':'spec.graphql.org/October2021/','pig29':'pig.apache.org/docs/r0.17.0/basic.html'}.get(k,'esolangs.org/wiki/'+name)
  reg(k,'python',['-B','/tools/spire48629a/'+k[:-2]+'.py'],tests[k],ref)
