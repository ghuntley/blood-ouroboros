from json import dumps
def korr(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{','{{').replace('}','}}')+')\n'
wrap={'korr':korr}
labels={'korr':['Korr','refkinscallv/korr']}
def register(reg):
 reg('korr',"teamrusteh",[],[('print(6*7)', '42\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/refkinscallv/korr')
