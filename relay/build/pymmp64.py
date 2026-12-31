import json
def positron(s):
 assert s.endswith('\n')
 return 'emit = function { print@$1; }; emit@'+json.dumps(s[:-1],ensure_ascii=False).replace(r'\"',r'\x22')+';\n'
wrap={'positron':positron}
labels={'positron':['Positron','Independent Positron subset (alexander-liao specification)']}
def register(reg):
 reg('positron','python',['-B','/tools/pymmp64/run.py'],[('m = function { return $1 * $2; }; print@(m@(6,7));\n','42\n'),('foreach [3,5] do { print@($1+1); };\n','4\n6\n'),(positron('Alpha "a"\\x\nGamma\n'),'Alpha "a"\\x\nGamma\n')],'github.com/alexander-liao/positron')
