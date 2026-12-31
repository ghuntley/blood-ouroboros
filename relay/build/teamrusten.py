from json import dumps
def sk(s):
 assert s.endswith(' \n')
 return 'print('+dumps(s[:-2],ensure_ascii=False)+')\n'
wrap={'sk':sk}
labels={'sk':['SK','aloyak/SK']}
def register(reg):
 reg('sk','teamrusten',[],[('print(6*7)','42 \n'),('print("Hi")','Hi \n'),('print("a\\nb")','a\nb \n')],'github.com/aloyak/SK')
