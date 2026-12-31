from json import dumps
from goteaml import line
def jispjson(s):
 return dumps({'code':[['push',line(s)],['push','\n'],['concat']]},ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'jispjson':jispjson}
labels={'jispjson':['Jisp (flintwinters JSON stack language)','flintwinters/jisp']}
def register(reg):
 reg('jispjson','goteameajispjson',[],[('{"code":[["push",6],["push",7],["mul"]]}','42'),(jispjson('abc\n'),'abc\n')],'github.com/flintwinters/jisp')
