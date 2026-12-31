from json import dumps
def opdlang(s):
 assert s.isascii()
 return 'print('+dumps(s,ensure_ascii=False)+')\n'
wrap={'opdlang':opdlang}
labels={'opdlang':['Opd Lang','hadydotai/opdlang']}
def register(reg):
 reg('opdlang','goteamdiopdlang',[],[('val x = 6\nprint(x*7)','42'),(opdlang('abc\n'),'abc\n')],'github.com/hadydotai/opdlang')
def golem(s):
 from goteamdf import golem as base
 return ''.join(c if ord(c)<128 else chr(92)+'u{'+format(ord(c),'x')+'}' for c in base(s))
