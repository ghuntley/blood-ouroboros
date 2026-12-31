def lulascript(s):
 assert '"' not in s and s.endswith('\n')
 return 'TOME NO SEU CU SO LULA DIZ O QUE LULA PODE FAZER "'+s[:-1]+'"; VAI LA MEU PIRRAIA\n'
wrap={'lulascript':lulascript}
labels={'lulascript':['LulaScript','lulascript 0.0.1 / QuickJS']}
def register(reg):
 reg('lulascript','qjs',['--std','--script','/tools/teamjsiljk-lulascript.js'],[('TOME NO SEU CU SO LULA DIZ O QUE LULA PODE FAZER 6*7; VAI LA MEU PIRRAIA','42\n'),('TOME NO SEU CU SO LULA DIZ O QUE LULA PODE FAZER (35-5)/3; VAI LA MEU PIRRAIA','10\n')],'www.npmjs.com/package/lulascript/v/0.0.1')
