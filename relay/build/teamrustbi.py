from json import dumps
import re
def quote(s):return dumps(s,ensure_ascii=False)
def oy(expr):return '~main<argc><argv>{<print<'+expr+'>;>}'
wrap={'fiddlerscript':lambda s:quote(s)+';','ocypode':lambda s:oy('><'.join(map(quote,re.split(r'(?<=\\)(?=[nrt])',s))))}
labels={'fiddlerscript':['Fiddler Script','fiddler-script'],'ocypode':['Ocypode','ocypode-lang']}
def register(reg):
 reg('fiddlerscript','teamrustbi',['fiddlerscript'],[('let x = 6; x*7;','42'),('"abc";','abc')],'crates.io/crates/fiddler-script')
 reg('ocypode','teamrustbi',['ocypode'],[(oy('len<"hello">'),'5'),(oy('"Hello"'),'Hello')],'github.com/TheAwiteb/ocypode-lang')
