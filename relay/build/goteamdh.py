from goteaml import line
from json import dumps
def splash(s):return 'module relay\nfn main(){println('+dumps(line(s),ensure_ascii=False)+')}\n'
wrap={'splash':splash}
labels={'splash':['Splash','gosplash/splash']}
def register(reg):
 reg('splash','goteamdhsplash',[],[('module invoice\nfn main(){println(6*7)}','42\n'),(splash('abc\n'),'abc\n')],'github.com/gosplash/splash')
