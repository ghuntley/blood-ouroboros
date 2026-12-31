from json import dumps as q
D='__INSERT_TABLE__'
def app(defs,body):
 return 'import leon.lang._\nimport leon.io.StdOut\nobject Main {\n'+defs+'\n def main(args: Array[String]): Unit = { '+body+' }\n}\n'
def fun(name,lookup):
 cases=''.join('if (c == '+q(k)+') '+q(v)+' else ' for k,v in sorted(lookup.items()))
 return ' def '+name+'(s: String, i: BigInt): Unit = { if (i < s.bigLength()) { val c = s.bigSubstring(i, i + 1); StdOut.print('+cases+'""); '+name+'(s, i + 1) } }\n'
def emit(s):return 'StdOut.print('+q(s)+')'
def leon(t):
 return app(fun('walk',t.lookup),emit(t.header)+'; walk('+q(t.payload)+', BigInt(0)); '+emit(t.tail))
wrap={'leon52':leon}
labels={'leon52':['Leon','Leon library StdOut and BigInt string traversal / CPython WASI']}
controls=[(app('','StdOut.println(7 * 6)'),'42\n'),(app(fun('paint',{'a':'XY','b':'!'}),'paint("baa", BigInt(0))'),'!XYXY'),(app(fun('dig',{'7':'seven','5':'five'}),'dig("5775", BigInt(2)); StdOut.print("!")'),'sevenfive!'),(app('','StdOut.print(34 - 5)'),'29')]
negative=app('','unknown("q", BigInt(0))')
def register(reg):reg('leon52','python',['-B','/tools/sky58052a/run.py'],controls,'github.com/epfl-lara/leon')
