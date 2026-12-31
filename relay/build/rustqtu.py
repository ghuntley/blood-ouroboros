import json
def rsec(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace('{','{{').replace('}','}}')+')\n'
wrap={'rsec':rsec}
labels={'rsec':['R (a737812)','a737812/r-lang']}
def register(reg):
 reg('rsec','rustqtu',[],[('let a = 35\nprint("{a + 7}!")','42!\n'),('let mut count = 6\ncount += 1\nprint(count)','7\n'),('print(6 * 7)','42\n')],'github.com/a737812/r-lang')
