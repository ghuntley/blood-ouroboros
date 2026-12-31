from goteaml import line
from json import dumps
def zythex(s):
 t=line(s)
 assert t==t.strip() and '\n' not in t and not t.isdecimal()
 return 'zylet next = '+t+'\nzyth.print <next>\n'
wrap={'zythex':zythex,'contin':lambda s:'print('+dumps(line(s),ensure_ascii=False)+', halt);\n'}
labels={'zythex':['Zythex','zhao-leihan/zythex-language-beta-v0.1'],'contin':['Contin','xyzzyapps/contin']}
def register(reg):
 reg('zythex','goteambvzythex',[],[('zylet x = 42\nzyif (x == 42):\nzyth.print <yes>\nzelxe:\nzyth.print <no>','yes\n'),(zythex('abc\n'),'abc\n')],'github.com/zhao-leihan/zythex-language-beta-v0.1')
 reg('contin','goteambvcontin',[],[('print(6*7, halt);','42\n'),(wrap['contin']('abc\n'),'abc\n')],'github.com/xyzzyapps/contin')
