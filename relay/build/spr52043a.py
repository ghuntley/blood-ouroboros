import json
D='__INSERT_TABLE__'
table=tuple(str(i)+'u,' for i in range(128))
def numeric(s):return ''.join(map(table.__getitem__,s.encode('ascii')))
class Array(str):pass
start='@group(0) @binding(0) var<storage, read_write> dst: array<u32>; @compute @workgroup_size(1) fn main(@builtin(global_invocation_id) id: vec3<u32>) { let a = array<u32>('
end='); dst[id.x] = a[id.x]; }\n'
def wgsl(s):
 t=Array(start+D.join(map(numeric,s.split(D)))+end)
 t.target=s
 return t
def linda(s):
 if isinstance(s,Array):
  return 'char *s; out("source", '+json.dumps(s.target)+'); in("source", ?s); printf("'+start+'"); for (int i=0; s[i]; i++) printf("%du,",s[i]); printf('+json.dumps(end)+');\n'
 return 'char *s; out("message", '+json.dumps(s)+'); in("message", ?s); printf("%s",s);\n'
def wcps(s):return 'for $c in (sample) return identifier(setIdentifier($c,'+json.dumps(s)+'))\n'
def fcp(s):return 'main(X) :- true | X = '+json.dumps(s).replace('#',r'\u0023')+'.\n'
def goed(s):return 'MODULE Relay. IMPORT Strings. PREDICATE Main : String. Main(x) <- x = '+json.dumps(s).replace('#',r'\u0023')+'.\n'
def spark(s):
 assert s.endswith('\n')
 return "procedure MAIN()\n"+''.join("print ('"+line.replace("'","''")+"')\n" for line in s[:-1].split('\n'))+'end MAIN\n'
def godds(s):
 assert s.endswith('\n')
 return '#CELLS_COUNT 1\n#CELLS_GRAPH\n0\n#END\n#CELL 0 Main\n'+''.join('PRINTNL "'+line.replace('"','""')+'" 0\n' for line in s[:-1].split('\n'))+'#END\n#END_ALL\n'
wrap={'wgsl43':wgsl,'linda43':linda,'wcps43':wcps,'fcp43':fcp,'goed43':goed,'spark43':spark,'godds43':godds}
labels={
'wgsl43':['WGSL','WGSL u32 array compute kernels and ASCII storage capture / CPython WASI'],
'linda43':['Linda','C-Linda tuple space statements and byte iteration / CPython WASI'],
'wcps43':['WCPS','WCPS coverage aggregates, metadata and filtering / CPython WASI'],
'fcp43':['FCP','Flat Concurrent Prolog guarded clauses and dataflow / CPython WASI'],
'goed43':['Gödel','Gödel typed string bindings and conjunction / CPython WASI'],
'spark43':['SPARKS','SPARKS scalar procedures and expressions / CPython WASI'],
'godds43':['GoDDS - Graph of Distributed Data Structures','GoDDS single-cell integer registers and output / CPython WASI']}
refs={'wgsl43':'www.w3.org/TR/2026/CRD-WGSL-20261128/','linda43':'lindaspaces.com/book/chap3.html','wcps43':'docs.ogc.org/is/08-068r3/08-068r3.html','fcp43':'www.cs.cmu.edu/Groups/AI/lang/prolog/impl/parallel/fcp/0.html','goed43':'dennisdarland.com/my_sw_projects/goedel/v1_3_27/doc/book.pdf#page=61','spark43':'lpuguidecom.wordpress.com/wp-content/uploads/2017/04/fundamentals-of-data-structures-ellis-horowitz-sartaj-sahni.pdf#page=37','godds43':'github.com/proman3419/Graph-of-Distributed-Data-Structures/tree/31c99c7986ca3c701378e76f3d803f82723cef38'}
def kernel(s,e):return start+numeric(s)+end.replace('a[id.x];','a[id.x]'+e+';')
def cell(body):return '#CELLS_COUNT 1\n#CELLS_GRAPH\n0\n#END\n#CELL 0 Main\n'+body+'\n#END\n#END_ALL\n'
def proc(body):return 'procedure MAIN()\n'+body+'\nend MAIN'
def query(body):return 'for $c in (sample) '+body
def main(body):return 'MODULE Relay. IMPORT Strings. PREDICATE Main : String. Main(x) <- '+body+'.'
tests={
'godds43':[(cell('SET R0 6\nMUL 7\nPRINT R0 0'),'42'),(cell('SET R1 66\nSWAP\nSUB 1\nPRINT_CHAR R0 0'),'A'),(cell('SET R0 13\nMOD 5\nPRINTNL R0 1'),'Main: 3\n')],
'spark43':[(proc('x <- 6\nprint (x*7)'),'42\n'),(proc('print (3+4*5)'),'23\n'),(spark("a'b\n"),"a'b\n")],
'goed43':[(main('y = "a" & x = y ++ y'),'aa'),(main('x = "ab" ++ "cd" & x = "abcd"'),'abcd'),(goed('a"b'),'a"b')],
'fcp43':[('main(X) :- true | X is A * 7, A = 6.','42'),('main(X) :- 3 < 2 | X = 0. main(X) :- true | X = 8.','8'),('main(X) :- 2 < 9 | X = 4. main(X) :- true | X = 2.','4')],
'wcps43':[(query('return add($c) * 4 + 2'),'42'),(query('where min($c) > 2 return max($c)'),''),(query('return avg($c)'),'2.5'),(wcps('Hi'),'Hi')],
'linda43':[('int n; out("a",6); in("a",?n); printf("%d",n*7);','42'),('int x; out("a",2); rd("a",?x); printf("%d",x); in("a",?x); printf("%d",x);','22'),(linda(wgsl('AB')),wgsl('AB'))],
'wgsl43':[(kernel('AB','+1u'),'BC'),(kernel('xy','^32u'),'XY'),(kernel('CD','-2u'),'AB')]}
bad={'godds43':cell('SET R2 3'),'spark43':proc('print (y)'),'goed43':main('x = "a" & x = "b"'),'fcp43':'main(X) :- true | X = Y.','wcps43':query('return add($missing)'),'linda43':'int n; in("none",?n);','wgsl43':start+'99x,'+end}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spr52043a/go.py',k],tests[k],refs[k])
