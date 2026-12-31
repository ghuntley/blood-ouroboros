def rifp(s):
 assert '\n' not in s and '\r' not in s
 return '@s=~'+s+'\n!s ~=[] emit\n;emit\n$s\n'
wrap={'rifp':rifp}
labels={'rifp':['RIfP','Original string-rewriting interpreter / CPython WASI']}
controls=[('@x=aaab\n;loop\n!x a=[] loop\n$x\n','b'),('@x=three\n!x ee=ow skip\n@x=oops\n;skip\n$x\n','throw'),('@n=0\n!n 1=2 skip\n$n\n;skip\n$n\n','00'),(rifp('a=b c!'),'a=b c!')]
negative='@s=a\n!s a=b missing\n'
def register(reg):
 reg('rifp','python',['-B','/tools/comet46b.py'],controls,'esolangs.org/w/index.php?title=RIfP&oldid=164450')
