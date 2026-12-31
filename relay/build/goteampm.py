from goteaml import line
def pvneon(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return 'print("'+t+'");\n'
wrap={'pvneon':pvneon}
labels={'pvneon':['PV-Neon','parth-shah-dev/PV-Neon-Lang']}
def register(reg):
 reg('pvneon','python',['-B','/tools/goteampm/pvrun.py'],[('let x = 6; print(x * 7);','42\n'),('print("hi");','hi\n'),('for i in 1 to 3 { print(i * i); }', '1\n4\n9\n')],'github.com/parth-shah-dev/PV-Neon-Lang')
def tapo(s):
 assert s.endswith('\n')
 t=s[:-1]
 tail=''
 for c in [92,34,39,10,13]:
  if chr(c) not in t:continue
  marker='~TP'+str(c)+'~'
  assert marker not in t
  t=t.replace(chr(c),marker)
  tail+=".replace('"+marker+"',("+str(c)+").chr())"
 return "println('"+t+"'"+tail+")\n"
