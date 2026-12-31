from json import dumps
def eze(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'Say '+dumps(s,ensure_ascii=False)+'.\n'
wrap={'eze':eze}
labels={'eze':['EZE','Xqlymbrozch/EZE-programming-language']}
def register(reg):
 reg('eze',"teamrustjz",[],[('Set score to 6 times 7. Show score.', '42\n'), ('Say "Hi".', 'Hi\n'), ('Say "a\\nb".', 'a\nb\n')],'github.com/Xqlymbrozch/EZE-programming-language')
