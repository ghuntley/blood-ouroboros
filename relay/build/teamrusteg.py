from json import dumps
def shayarscript(s):
 assert s.endswith('\n')
 assert s.isascii() and "{" not in s
 s=s[:-1]
 return 'dikhao '+dumps(s,ensure_ascii=False)+';\n'
wrap={'shayarscript':shayarscript}
labels={'shayarscript':['ShayarScript','aaveshdev/shayarscript']}
def register(reg):
 reg('shayarscript',"teamrusteg",[],[('dikhao 6*7;', '42\n'), ('dikhao "Hi";', 'Hi\n'), ('dikhao "a\\nb";', 'a\nb\n')],'github.com/aaveshdev/shayarscript')
