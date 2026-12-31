import json
def literal(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def obsidian(s): return 'speak('+literal(s)+')\n'
def machina(s): return 'goal "Relay"\ntask main\n  print '+literal(s)+'\n'
def pylpex(s): return 'print('+literal(s)+')\n'
wrap={'obsidian':obsidian,'machina':machina,'pylpex':pylpex}
labels={'obsidian':['Obsidian','srisre583/obsidian-lang'],'machina':['Machina','patchen0518/machina'],'pylpex':['Pylpex','Golto/pylpex']}
def register(reg):
 for key,runner,controls in [
 ('obsidian','obsidian/run.py',[('forge n = 6\nspeak(n * 7)\n','42\n'),('mold add(a, b) {\n cool a + b\n}\nspeak(add(2, 3))\n','5\n')]),
 ('machina','mrun.py',[('goal "Multiply"\ntask main\n  6 -> x\n  print x * 7\n','42\n'),('goal "Add"\ntask main\n  print 2 + 3\n','5\n')]),
 ('pylpex','prun.py',[('function add(x) { return x + 1 }\nprint(add(41))\n','42\n'),('x = 2\nprint(x + 3)\n','5\n')])]:
  reg(key,'python',['-B','/tools/pymmp10/'+runner],controls+[(wrap[key]('a"b\n'),'a"b\n')],'github.com/'+labels[key][1])
