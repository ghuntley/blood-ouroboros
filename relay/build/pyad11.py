from json import dumps
def line(s):
 assert s.endswith('\n') and not any(c in s for c in '\r\b\f')
 return dumps(s[:-1],ensure_ascii=False)
def aure(s):return 'print('+line(s)+')\n'
def copobot(s):return 'mostrar('+line(s)+')\n'
wrap={'aure':aure,'copobot':copobot}
labels={'aure':['Aure','bnjdpn/aure-lang'],'copobot':['CopoBot','KlebersonDuarte/copobot-lang']}
def register(reg):
 for n,f,x,y in [('aure','au','fn makeAdder(base) { fn(x) { base + x } }\nlet add10 = makeAdder(10)\nprint(add10(32))','print(2 + 3)'),('copobot','co','variavel x = 6\nmostrar(x * 7)','mostrar(2 + 3)')]:
  reg(n,'python',['-B','/tools/pyad11/'+f+'.py'],[(x,'42\n'),(y,'5\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
