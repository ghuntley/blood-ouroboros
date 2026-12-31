from json import dumps
def kilat(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+')\n'
wrap={'kilat':kilat}
labels={'kilat':['Kilat','juw12/kilat']}
def register(reg):
 reg('kilat',"teamrustix",[],[('print(3 m in cm)', '300.0\n'), ('print("Hi")', 'Hi\n'), ('print("a\\nb")', 'a\nb\n')],'github.com/juw12/kilat')
