from json import dumps
def simpleexpr(s):return dumps(s,ensure_ascii=False)+'\n'
wrap={'simpleexpr':simpleexpr}
labels={'simpleexpr':['Simple Expressions','simple-expressions']}
def register(reg):
 reg('simpleexpr','teamrustdg',[],[('6*7','42'),('"Hi"','Hi'),('"a\\nb"','a\nb')],'github.com/abatkin/expressions-rs')
