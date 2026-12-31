from json import dumps
def streamit(s):
 assert s.endswith('\n')
 return 'void->void filter Relay { work { println('+dumps(s[:-1],ensure_ascii=False)+'); } }\n'
wrap={'streamit':streamit}
labels={'streamit':['StreamIt','Single-iteration StreamIt filters / CPython WASI']}
def register(reg):
 reg('streamit','python',['-B','/tools/nova24b.py'],[
 ('void->void pipeline P { add A(); add B(); } void->int filter A { work push 1 { push(7); } } int->void filter B { work pop 1 { println(pop()*6); } }','42\n'),
 ('void->void filter Main { work { int x=2+3*4; println(x-3); println(x); } }','11\n14\n'),
 ('void->void pipeline Main { add A(); add B(); add C(); } void->int filter A { work push 1 { push(9); } } int->int filter B { work pop 1 push 1 { push(pop()+2); } } int->void filter C { work pop 1 { println(pop()); } }','11\n')],'groups.csail.mit.edu/cag/streamit/papers/streamit-cookbook-2.0.pdf')
