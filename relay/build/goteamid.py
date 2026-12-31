from json import dumps
def mangle(s):
 return 'fn:string:concat('+dumps(s,ensure_ascii=False)+',"")\n'
wrap={'mangle':mangle}
labels={'mangle':['Mangle','google/mangle (functional expressions)']}
def register(reg):
 reg('mangle','goteamidmangle',[],[('fn:mult(2,fn:plus(11,10))','42'),('fn:string:concat("hello","world")','helloworld'),(mangle('a"b\\c\n'),'a"b\\c\n')],'github.com/google/mangle')
