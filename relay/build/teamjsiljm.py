from json import dumps
def lit(s):
 assert s.endswith('\n')
 return "'"+dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')+"'"
def iced(s):
 return 'pass = (x, cb) -> cb x\nawait pass '+lit(s)+', defer out\nconsole.log out\n'
def kaffeine(s):
 return 'console.log '+lit(s)+'\n'
wrap={'iced':iced,'kaffeine':kaffeine}
labels={'iced':['IcedCoffeeScript','iced-coffee-script 108.0.14 / QuickJS'],'kaffeine':['Kaffeine','kaffeine 0.1.5 / QuickJS']}
def register(reg):
 reg('iced','qjs',['--std','--script','/tools/teamjsiljm-iced.js'],[('mul = (x,y,cb) -> cb x*y\nawait mul 6,7,defer result\nconsole.log result','42\n'),('f = (cb) -> cb 4,9\nawait f defer a,b\nconsole.log a+b','13\n')],'www.npmjs.com/package/iced-coffee-script/v/108.0.14')
 reg('kaffeine','qjs',['--std','--script','/tools/teamjsiljm-kaffeine.js'],[('n = 6\nconsole.log n*7','42\n'),('console.log :hello','hello\n')],'www.npmjs.com/package/kaffeine/v/0.1.5')
