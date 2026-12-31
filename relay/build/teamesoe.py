from json import dumps
def nytescript(s):
 assert s.endswith('\n')
 return 'var relay = '+dumps(s[:-1],ensure_ascii=False)+'\nprint(relay)\n'
wrap={'nytescript':nytescript}
labels={'nytescript':['Nytescript','nnnGi/Nytescript']}
def register(reg):
 reg('nytescript','python',['-B','/tools/teamesoe/main.py'],[('class A\nfunc answer(self) -> 42\nend\nprint(A().answer())','42\n'),('print(6 * 7)','42\n'),('var h = "Hello"\nprint(h + "!")','Hello!\n'),(nytescript('a\n"\\b\n'),'a\n"\\b\n')],'github.com/nnnGi/Nytescript/tree/d2dfaf67e69580a7c57f8a2fdc380e6ff37e5d67')
