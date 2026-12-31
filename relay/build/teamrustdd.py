from json import dumps
def mq(s):return dumps(s,ensure_ascii=False)+'\n'
wrap={'mq':mq}
labels={'mq':['mq','mq-lang']}
def register(reg):
 reg('mq','teamrustdd',[],[('6*7','42'),('"Hi"','Hi'),('"a\\nb"','a\nb')],'github.com/harehare/mq')
