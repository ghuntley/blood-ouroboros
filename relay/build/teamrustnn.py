def terbium(s):
 import re
 assert '#' not in s and '\r' not in s
 return ''.join('pushstr '+part.replace('\n',r'\n')+'\nprint\n' for part in re.split(r'(?<=\\)(?=n)',s) if part)
wrap={'terbium_vm':terbium}
labels={'terbium_vm':['Terbium VM assembly','ayxan20145-prog/tvm']}
def register(reg):
 reg('terbium_vm','teamrustnn',[],[('push 6\npush 7\nmul\nprint','42'),('pushstr Hello\nprint','Hello'),('pushbool true\nprint','true'),('push 7\npush 3\nadd\nprint','10')],'github.com/ayxan20145-prog/tvm')
