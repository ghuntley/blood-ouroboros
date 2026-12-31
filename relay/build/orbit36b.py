def program(decl,rules,facts):
 return ':- use_module(library(chr)).\n:- chr_constraint '+decl+'.\n'+rules+'\n:- initialization(('+facts+')).\n'
def encode(s):
 assert '\0' not in s
 text=s.replace('\\','\\\\').replace("'","''").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return program('payload(+atom), flush_now(+int)','payload(X), flush_now(1) <=> write(X).',"payload('"+text+"'), flush_now(1)")
labels={'chr_rules':['Constraint Handling Rules','Local CHR ground multiset evaluator / CPython WASI']}
wrap={'chr_rules':encode}
controls=[
 (program('n/1, done/1','n(A), n(B) <=> C is A+B, n(C).\ndone(1), n(X) <=> write(X).','n(13), n(20), n(9), done(1)'),'42'),
 (program('price/2, order/1','price(K,V) \\ order(K) <=> write(V), nl.','price(a,5), order(a), order(b), order(a)'),'5\n5\n'),
 (program('edge/2','edge(X,Y), edge(Y,Z) ==> write(X), write(Z).','edge(a,b), edge(b,c), edge(x,y)'),'ac'),
 (program('num/1, done/1','num(A) \\ num(B) <=> A =< B | true.\nnum(N), done(1) <=> write(N).','num(9), num(2), num(8), done(1)'),'2'),
 (encode("line one's\nline two\\\n"),"line one's\nline two\\\n")]
def register(reg):reg('chr_rules','python',['-B','/tools/orbit36b/main.py'],controls,'www.swi-prolog.org/pldoc/man?section=chr-syntaxandsemantics')
