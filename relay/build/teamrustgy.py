from json import dumps
def belki(s):
 assert s.endswith('\n')
 s=s[:-1]
 return ''+dumps(s,ensure_ascii=False)+' |> print\n'
wrap={'belki':belki}
labels={'belki':['Belki','efegenc44/belki']}
def register(reg):
 reg('belki',"teamrustgy",[],[('6*7 |> print', '42\n'), ('"Hi" |> print', 'Hi\n'), ('"a\\nb" |> print', 'a\nb\n')],'github.com/efegenc44/belki')
