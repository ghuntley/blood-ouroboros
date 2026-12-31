from goteaml import line
from json import dumps
def sovy(s):
 assert '"' not in s and '\n' not in line(s)
 return 'imprimir "'+line(s)+'"\n'
wrap={'sovy':sovy}
labels={'sovy':['SovyLang','solara-lang/SovyLang']}
def register(reg):
 reg('sovy','goteambwsovy',[],[('imprimir 6*7','42\n'),('imprimir "hello" + " world"','hello world\n'),(sovy('abc\n'),'abc\n')],'github.com/solara-lang/SovyLang')
 reg('gambiarra','goteambwgambiarra',[],[('bota x = 6\nmostra x * 7','42\n'),(wrap['gambiarra']('a"b\\c\n'),'a"b\\c\n')],'github.com/erikomis/gambiarrascript')
wrap['gambiarra']=lambda s:'mostra '+dumps(line(s),ensure_ascii=False)+'\n'
labels['gambiarra']=['GambiarraScript','erikomis/gambiarrascript']
