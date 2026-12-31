from json import dumps
def bolo(s):
 assert s.endswith('\n')
 t=dumps(s[:-1],ensure_ascii=False)
 if '{' in t:t=t.replace('{','{{').replace('}','}}')
 return 'say('+t+')\n'
wrap={'bolo':bolo}
labels={'bolo':['Bolo','chriseerik1234-design/bolo']}
def register(reg):
 reg('bolo','python',['-B','/tools/pyad12/run.py'],[('to double(n) { n * 2 }\n21 |> double |> say','42\n'),('name = "Ada"\nsay("Hi {name}")','Hi Ada\n'),(bolo('a"b\n{x}\n'),'a"b\n{x}\n')],'github.com/chriseerik1234-design/bolo')
