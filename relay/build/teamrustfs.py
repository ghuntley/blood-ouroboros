from json import dumps
def khollang(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'output '+dumps(s,ensure_ascii=False)+'\n'
wrap={'khollang':khollang}
labels={'khollang':['Khollang','s0urcedev/khollang-v2']}
def register(reg):
 reg('khollang',"teamrustfs",[],[('output 6*7', '42\n'), ('output "Hi"', 'Hi\n'), ('output "a\\nb"', 'a\nb\n')],'github.com/s0urcedev/khollang-v2')
