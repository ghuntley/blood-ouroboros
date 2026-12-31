from json import dumps
def exprlang(s):
 return ''+dumps(s,ensure_ascii=False)+'\n'
wrap={'exprlang':exprlang}
labels={'exprlang':['ExprLang','Zcytxcbyz/ExprLang']}
def register(reg):
 reg('exprlang',"teamrusthh",[],[('fn square(x) = x * x; square(6) + 6', '42'), ('"Hi"', 'Hi'), ('"a\\nb"', 'a\nb')],'github.com/Zcytxcbyz/ExprLang')
