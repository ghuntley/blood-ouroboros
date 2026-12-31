from json import dumps
from goteaml import line
def tklang(s):return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'tklang':tklang}
labels={'tklang':['Tiny Script (tklibs)','gamedevboy/tscript']}
def register(reg):
 reg('tklang','goteamdgtklang',[],[('func seven(x){return x*7} println(seven(6))','42\n'),(tklang('abc\n'),'abc\n')],'github.com/gamedevboy/tscript')
