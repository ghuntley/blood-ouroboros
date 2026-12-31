def fxy(s):
 assert s.endswith('\n') and not any(x in s[:-1] for x in ('"','\r'))
 return 'function relay()\n'+''.join('["'+line+'"]\n' for line in s[:-1].split("\n"))
wrap={'functionxy':fxy}
labels={'functionxy':['Function x(y)','Independent Function x(y) subset / CPython WASI']}
def register(reg):
 reg('functionxy','python',['-B','/tools/atlas10g/fxy.py'],[
 ('function start()\n[fac(5)]\nfunction fac(n)\n-> (n < 2)<1, n * {n - 1}>\n','120\n'),
 ('function start(x | 6)\nvar y: x\ny *& 7\n[y]\n','42\n'),
 ('function start()\n`"abc" + "def"\n[2 + 3 * 4]\n','abcdef14\n'),
 (fxy('a b # xyz\\n\n'),'a b # xyz\\n\n')],'esolangs.org/w/index.php?title=Function_x(y)&oldid=73087')
class Program(str):pass
def with_ael(s):
 assert s.isascii() and '"' not in s and '\n' not in s
 p=Program('function relay()\n`"'+s+'"\n')
 p.ael=s
 return p
def golfer(s):
 import atlas10c,atlas10e
 p='function relay()\n`"'
 return atlas10c.nogolfersland(p)[:-1].replace(chr(96),chr(34)+"86*2*"+chr(34))+atlas10e.convert(s.ael)[:-1]+atlas10c.nogolfersland('"\n')
