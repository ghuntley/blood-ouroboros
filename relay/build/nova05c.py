def encode(s):
 assert s.endswith('\n')
 t=s[:-1].translate({39:"\\'",92:'\\\\',10:'\\n',13:'\\r',9:'\\t'})
 return "g.addV('message').property('text','"+t+"').values('text')\n"
wrap={'gremlin':encode}
labels={'gremlin':['Gremlin','Independent property graph traversal subset / Python WASI']}
controls=[
 ("g.inject(6,2,6,3).dedup().order().limit(2).sum()\n",'5\n'),
 ("g.addV('person').property('name','Ann').as('a').addV('person').property('name','Ben').addE('knows').from('a').outV().out('knows').values('name')\n",'Ben\n'),
 ("g.addV('user').property('age',31).hasLabel('user').has('age',31).count()\n",'1\n'),
 ("g.inject(7,3,4,7).order().range(1,3)\n",'4\n7\n'),
 (encode("a'\\b\n\tc\n"),"a'\\b\n\tc\n")]
def register(reg):
 reg('gremlin','python',['-B','/tools/nova05c/gremlin.py'],controls,'tinkerpop.apache.org/docs/current/reference/')
