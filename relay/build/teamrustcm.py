from json import dumps
def uni(s):
 return dumps(s,ensure_ascii=False)+'\n'
wrap={'uni':uni}
labels={'uni':['Uni','uni-core']}
def register(reg):
 reg('uni','teamrustcm',[],[('6 7 *','42'),("'square [dup *] def 5 square",'25')],'github.com/edadma/uni')
