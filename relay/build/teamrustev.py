from json import dumps
def moro(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'fn main(){print('+dumps(s,ensure_ascii=False)+');}\n'
wrap={'moro':moro}
labels={'moro':['Moro','rashatenb/moro-lang']}
def register(reg):
 reg('moro',"teamrustev",[],[('fn main(){print(6*7);}', '42\n'), ('fn main(){print("Hi");}', 'Hi\n'), ('fn main(){print("a\\nb");}', 'a\nb\n')],'github.com/rashatenb/moro-lang')
