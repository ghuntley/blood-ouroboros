import json
def mona(s):
 assert s.endswith('\n')
 return 'println('+json.dumps(s[:-1])+');\n'
wrap={'mona':mona}
labels={'mona':['Mona','MEPalma/Mona']}
def register(reg):
 reg('mona','python',['-B','/tools/minemona/run.py'],[('println(6 * 7);','42\n'),('decl sq(x) { println(x*x); } sq(7);','49\n'),(mona('a"b\\c d\nnext\n'),'a"b\\c d\nnext\n')],'github.com/MEPalma/Mona/tree/676a2f9b8d979e0c232201343cafd88c781b9fb4')
