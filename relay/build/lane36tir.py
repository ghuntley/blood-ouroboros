def tir(s):
 assert s.endswith('\n') and '⦀' not in s
 return s[:-1]+'⦀\n'
wrap={"tir":tir}
labels={"tir":["Tir","independent QuickJS interpreter (UTF-8 subset)"]}
def register(reg):
 reg('tir','qjs',['--std','--script','/tools/lane36tir-tir.js'],[('45 3 -','42\n'),('«blood» « loop» +','blood loop\n'),('23 5 % ⟁ 7 +','3\n10\n'),('«a«b»c»⨞','a«b»c\n')],'github.com/ConorOBrien-Foxx/Tir/tree/6ccc16ea91e714e7fcd50395f8534a72a5781dd1')
