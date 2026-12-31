from json import dumps
def dreamberd(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')!\n'
wrap={'dreamberd':dreamberd}
labels={'dreamberd':['DreamBerd','Quantumlyy/GulfOfAmerica']}
def register(reg):
 reg('dreamberd',"teamrustgk",[],[('const const scores = [6, 7]! print(scores[-1] * scores[0])!', '42\n'), ('print("Hi")!', 'Hi\n'), ('print("a\\nb")!', 'a\nb\n')],'github.com/Quantumlyy/GulfOfAmerica')
