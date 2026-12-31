from json import dumps
def clove(s):
 return ''+dumps(s,ensure_ascii=False)+'\n'
wrap={'clove':clove}
labels={'clove':['Clove','tardy-sh/clove-lang']}
def register(reg):
 reg('clove',"teamrustho",[],[('"hello".upper()', 'HELLO'), ('"Hi"', 'Hi'), ('"a\\nb"', 'a\nb')],'github.com/tardy-sh/clove-lang')
