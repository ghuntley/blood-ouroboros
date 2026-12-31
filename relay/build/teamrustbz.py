from json import dumps
def sphinx(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'sphinx':sphinx}
labels={'sphinx':['Sphinx','sphinx-lang']}
def register(reg):
 reg('sphinx','teamrustbz',[],[('print(6*7)','42\n'),('print("Hi")','Hi\n')],'github.com/mwerezak/sphinx-lang')
