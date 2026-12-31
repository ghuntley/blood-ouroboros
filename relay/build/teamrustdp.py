def func(s):
 assert '"' not in s and '\\n' not in s
 return 'write("'+s+'")\n'
wrap={'func':func}
labels={'func':['Func','utshowmh/func']}
def register(reg):
 reg('func','teamrustdp',[],[('write(6*7)','42'),('write("Hi")','Hi'),('write("a\\nb")','a\nb')],'github.com/utshowmh/func')
def royal_outer(s):
 from json import dumps
 esc="".join(("\\u%04x"%ord(c)) if (c in chr(92)+chr(34)+chr(96)+"(" or ord(c)<32) else c for c in s)
 return '+('+chr(96)+dumps(esc)[1:-1]+chr(96)+','+chr(96)*2+')\n'
wrap['royal']=royal_outer
