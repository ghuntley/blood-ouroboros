def splus(s):
 assert s.isascii()
 esc={c:'\\%03o'%c for c in [*range(33),34,36,44,59,92,127]}
 return 'cat("'+s.translate(esc)+'")\n'
wrap={'splus43':splus}
labels={'splus43':['S-PLUS','Local S-PLUS vector expression subset / CPython WASI']}
controls=[('v <- c(4,2,6)\ncat(mean(v),sum(v))','4 12'),('cat(rev(1:4),sep="-")','4-3-2-1'),('cat(sqrt(c(4,9,25)))','2 3 5'),(splus('a"b\n;\\'),'a"b\n;\\')]
def register(reg):reg('splus43','python',['-B','/tools/nova43b/sp.py'],controls,'en.wikipedia.org/wiki/S-PLUS')
