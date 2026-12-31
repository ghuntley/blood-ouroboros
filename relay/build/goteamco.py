from goteaml import line
from goteamcd import single
def cobalt(s):
 from json import dumps
 return "out '"+dumps(line(s),ensure_ascii=False)[1:-1].replace('\\"','\\u0022').replace("'","\\u0027").replace("{","\\u007b").replace("}","\\u007d")+"'\n"
def emo(s):
 assert '"' not in s
 return 'println("'+line(s)+'")\n'
wrap={'emolang':emo}
labels={'emolang':['Emo','zurmokeeper/emo']}
def register(reg):
 reg('emolang','goteamcoemolang',[],[('var x = func() -> Int { return 42 }\nprintln(x())','42\n'),(emo('abc\n'),'abc\n')],'github.com/zurmokeeper/emo')
