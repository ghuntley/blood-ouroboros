from json import dumps
def kaon(s):
 assert s.endswith('\n')
 s=s[:-1]
 literal=dumps(s,ensure_ascii=False)
 literal=''.join(c if ord(c)<128 else '\\u{'+format(ord(c),'x')+'}' for c in literal)
 return 'print('+literal+')\n'
wrap={'kaon':kaon}
labels={'kaon':['Kaon','PlutonianHacker/kaon-lang']}
def register(reg):
 reg('kaon',"teamrustmq",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/PlutonianHacker/kaon-lang')
