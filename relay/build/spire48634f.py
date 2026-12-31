import json
def encode(s):return '=> '+json.dumps(s,ensure_ascii=False)+'\n'
wrap={'esomath':encode}
labels={'esomath':['Esomath','Esomath variables, expressions, guarded statements and output / CPython WASI']}
controls=[('x = 2\n=> x ^ 5 + 10','42'),('α = 4\n{α>3,\n=> "yes"\n}\n{α<2,\n=> "no"\n}','yes'),(encode('a\n"b'),'a\n"b')]
negative='=> undefined'
def register(reg):reg('esomath','python',['-B','/tools/spire48634f/run.py'],controls,'esolangs.org/w/index.php?title=Esomath&oldid=197772')
