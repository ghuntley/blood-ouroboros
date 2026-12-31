import re
def ouroboros(s):
 assert s.isascii()
 words=[str(ord(p))+' ' if p in '"\r\n' else '"'+p+'"' for p in reversed(re.split(r'(["\n\r])',s)) if p]
 return 'S'+''.join(words)+'1(\nsL!67108864*wSoL!('
wrap={'ouroboros':ouroboros}
labels={'ouroboros':['Ouroboros','DLosc / QuickJS + BiwaScheme scheduler']}
def register(reg):
 reg('ouroboros','qjs',['--std','--script','/tools/schemetwentyfour/ouroboros.js'],[
 ('.n1+.9>(','0123456789'),('"Hi"oo1(','Hi'),('6 7*n1(','42'),
 ('S"Hello, World!"1(\newSoL!(','Hello, World!'),(ouroboros('a"b\nc'), 'a"b\nc')],
 'github.com/dloscutoff/esolangs/tree/master/Ouroboros')
