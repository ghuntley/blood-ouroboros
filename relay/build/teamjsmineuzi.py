def xana(s):
 assert s.endswith('\n')
 escaped=(s[:-1].replace('%','%25').replace('"','%22').replace("'",'%27')
          .replace('\\','%5C').replace('\n','%0A').replace('\r','%0D'))
 return "grita-ae(decodifica-url('"+escaped+"'))\n"
wrap={'xana':xana}
labels={'xana':['XanaScript','xanascript 3.2.0 / QuickJS']}
examples=[('cria x = 6\ngrita-ae(x * 7)\n','42\n'),('resolve sq(x) { volta x*x }\ngrita-ae(sq(8))\n','64\n')]
def register(reg):
 reg('xana','qjs',['--std','--script','/tools/teamjsmineuzi-xana.js'],examples,'registry.npmjs.org/xanascript/3.2.0')
