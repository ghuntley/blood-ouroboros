from json import dumps
def k0(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'k0':k0}
labels={'k0':['K0','CooperZhuang/k0']}
def register(reg):
 reg('k0',"teamrustjw",[],[('twice(n)=n+n;print(twice(21))', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/CooperZhuang/k0')
