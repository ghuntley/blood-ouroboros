import json
def orbitlang(s):
 assert s.endswith('\n')
 return 'show '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'orbitlang':orbitlang}
labels={'orbitlang':['OrbitLang','amiralikazemi1321/orbitlang']}
def register(reg):
 reg('orbitlang','python',['-B','/tools/pymmp18/run.py'],[('n = 6\nshow n * 7\n','42\n'),('repeat 2:\n  show "go"\n','go\ngo\n'),(orbitlang('a"b\n'),'a"b\n')],'github.com/amiralikazemi1321/orbitlang')
