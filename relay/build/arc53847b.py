import json
D='__INSERT_TABLE__'
def program(ty,body,x):
 return '#include <iostream.h>\n#include <string.h>\nprocess spec Writer() { trans void send('+ty+'); };\nprocess body Writer() {\naccept send(v) {\n'+body+'\n}\n}\nint main() {\nprocess Writer p;\np = create Writer();\np.send('+x+');\nreturn 0;\n}\n'
def ccpp(s):
 return program('const char *','cout << "=[0 ";\nfor (int i = strlen(v)-1; i >= 0; --i) cout << (int)v[i] << " ";\ncout << "]\\n*=PRINTS HALT\\n";',json.dumps(s.original))
def table(t):
 assert t.isascii() and chr(0) not in t
 return t[::-1].translate({i:str(i)+' ' for i in range(128)})
class Code(str):pass
def stare(s):
 v=Code('=[0 '+D.join(table(x) for x in reversed(s.split(D)))+']\n*=PRINTS HALT\n')
 v.original=s
 return v
wrap={'ccpparc47':ccpp,'starearc47':stare}
labels={'ccpparc47':['Concurrent C++','Process rendezvous and stream writer subset / CPython WASI'],'starearc47':['Stare','Stack rewriting, pass guards and output subset / CPython WASI']}
def num(body,x):return program('int',body,x)
neg=[num('cout << v;','"x"'),'=[1]\n*=SWAP HALT']
def register(reg):
 reg('ccpparc47','python',['-B','/tools/arc53847b/ccpp.py'],[(num('cout << v*6;','7'),'42'),(num('cout << v << "," << v+1;','8'),'8,9'),(program('const char *','for (int i = strlen(v)-1; i >= 0; --i) cout << (int)v[i] << " ";','"Hi"'),'105 72 ')],'doi.org/10.1002/spe.4380181205')
 reg('starearc47','python',['-B','/tools/arc53847b/stare.py'],[('=[6 7]\n_2=MULT\n#42=PUTCH HALT','*'),('=[64]\n#64=PUSH(1) ADD\n#65=PUTCH HALT','A'),('=[0 99 98 97]\n*=PRINTS HALT','abc')],'esolangs.org/w/index.php?oldid=45268')
