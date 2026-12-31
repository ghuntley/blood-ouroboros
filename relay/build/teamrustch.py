from json import dumps
def tether(s):
 assert s.endswith('\n')
 return 'println('+dumps(s[:-1],ensure_ascii=False).replace('{',chr(92)+'{')+')\n'
wrap={'tetherscript':tether}
labels={'tetherscript':['TetherScript','tetherscript']}
def register(reg):
 reg('tetherscript','teamrustch',[],[('println(6 * 7)','42\n'),('fn main() { println("Hi") }','Hi\n')],'github.com/codetether/tetherscript')
