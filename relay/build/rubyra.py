import json
def crux(s):
 assert s.endswith('\n') and s.isascii()
 return 'print('+json.dumps(s[:-1]).replace('$','\\$')+')\n'
def capriccio(s):
 assert '"' not in s and s.endswith('\n') and '\n' not in s[:-1]
 return '"'+s[:-1]+'" print\n'
def erde(s):
 from teamluaa import erde as original
 return original(s).replace('"',r'\034')
wrap={'crux':crux,'capriccio':capriccio,'erde':erde}
labels={'crux':['Crux','romankhadka/crux-lang'],'capriccio':['Capricc-Io','maxbarsukov/capricc-io']}
def register(reg):
 for name,driver,tests in [
 ('crux','crux',[('print(6*7)','42\n'),('let greet = fn(name) -> "Hello, ${name}"\nprint(greet("world"))','Hello, world\n')]),
 ('capriccio','cap',[('set("person", Object clone)\nperson set("name", "Max")\nperson name print','Max\n'),('if(false,"bad" print,"yes" print)','yes\n')])]:
  reg(name,'ruby',['--disable-gems','/tools/rubyra/'+driver+'.rb'],tests,'github.com/'+labels[name][1])
