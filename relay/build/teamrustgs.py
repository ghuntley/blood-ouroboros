from json import dumps
def ciel(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'analyze('+dumps(s,ensure_ascii=False)+')\n'
wrap={'ciel':ciel}
labels={'ciel':['Ciel','Gabriel-C33/ciel-lang']}
def register(reg):
 reg('ciel',"teamrustgs",[],[('forge x = 6\ngate x > 5:\n    analyze(x * 7)\n', '42\n'), ('analyze("Hi")', 'Hi\n'), ('analyze("a\\nb")', 'a\nb\n')],'github.com/Gabriel-C33/ciel-lang')
