from json import dumps
from goteaml import line
def brick(s):
 return 'function main() { print('+dumps(line(s),ensure_ascii=False)+') }\n'
def goyda(s):
 return 'func main() { print('+dumps(s,ensure_ascii=False)+') }\n'
wrap={'brick':brick,'goyda':goyda}
labels={'brick':['Brick','AmritRai1234/brick'],'goyda':['goyda','supanygga/goyda']}
def register(reg):
 reg('brick','goteamdvbrick',[],[('function main() { print(6 * 7) }','42\n'),(brick('abc\n'),'abc\n')],'github.com/AmritRai1234/brick')
 reg('goyda','goteamdvgoyda',[],[("""func main() { s := "axb"; s[1] = 'c'; print(s) }""",'acb'),(goyda('abc\n'),'abc\n')],'github.com/supanygga/goyda')
