from json import dumps
def bbee(s):
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False)
 if '{' in t and '}' in t:t=t.replace('{','{{').replace('}','}}')
 return 'print '+t+'\n'
wrap={'bbee':bbee}
labels={'bbee':['b-lang','dimasbotyara/b-lang']}
def register(reg):
 reg('bbee','python',['-B','/tools/pyad6/run.py'],[('let n = 6\nprint n * 7','42\n'),('пусть имя = "Ada"\nпечать "Hi {имя}"','Hi Ada\n'),(bbee('a"b\n{c}\n'),'a"b\n{c}\n')],'github.com/dimasbotyara/b-lang')
