from goteaml import line
from json import dumps
def vietlang(s):
 return 'in('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'vietlang':vietlang}
labels={'vietlang':['VietLang','lehaidangofficial-dotcom/VietLang']}
def register(reg):
 reg('vietlang','goteamhmvietlang',[],[('in(2**3)','8\n'),('in(8//3)','2\n'),(vietlang('a"b\nc\n'),'a"b\nc\n')],'github.com/lehaidangofficial-dotcom/VietLang')
