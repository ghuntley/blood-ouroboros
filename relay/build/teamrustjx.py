from json import dumps
def kelew(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Ejacule '+dumps(s,ensure_ascii=False)+'\n'
wrap={'kelew':kelew}
labels={'kelew':['Kelew','Baxitts-wq/kelew-lang']}
def register(reg):
 reg('kelew',"teamrustjx",[],[('Kelew x = 6\nEjacule x * 7', '42\n'), ('Ejacule "Hi"', 'Hi\n'), ('Ejacule "a\\nb"', 'a\nb\n')],'github.com/Baxitts-wq/kelew-lang')
