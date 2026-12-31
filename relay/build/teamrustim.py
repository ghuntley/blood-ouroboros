from json import dumps
def europa(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'use io; io.println('+dumps(s,ensure_ascii=False)+');\n'
wrap={'europa':europa}
labels={'europa':['Europa','europalang/Europa-Lang']}
def register(reg):
 reg('europa',"teamrustim",[],[('use io; var map = {{1+1:42}}; io.println(map[2]);', '42\n'), ('use io; io.println("Hi");', 'Hi\n'), ('use io; io.println("a\\nb");', 'a\nb\n')],'github.com/europalang/Europa-Lang')
