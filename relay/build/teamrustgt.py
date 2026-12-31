from json import dumps
def llml(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'say replace('+dumps(s,ensure_ascii=False)+', char(92) plus char(92), char(92))\n'
wrap={'llml':llml}
labels={'llml':['LLML','darkoplayz3456-arch/LLML']}
def register(reg):
 reg('llml',"teamrustgt",[],[('set x to 6\nsay x times 7', '42\n'), ('say replace("Hi", char(92) plus char(92), char(92))', 'Hi\n'), ('say replace("a\\nb", char(92) plus char(92), char(92))', 'a\nb\n')],'github.com/darkoplayz3456-arch/LLML')
