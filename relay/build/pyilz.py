def jplamp(s):
 assert s.endswith('\n') and '"' not in s and '\\' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'jplamp':jplamp}
labels={'jplamp':['JPL (Ampferl)','Ampferl/jpl']}
def register(reg):
 reg('jplamp','python',['-B','/tools/pyilz/run.py'],[('function twice(n){\nreturn n*2\n}\nprint(twice(21))\n','42\n'),(jplamp('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/Ampferl/jpl')
def ksm_single(s):
 commands = []
 for i,c in enumerate([34,39,92,96,10,13]):
  if chr(c) in s:
   m=next(x for x in '@#%|?^~;:+=<>' if x not in s)
   assert m not in s
   s=s.replace(chr(c),m)
   commands.append('push '+m+'\npush '+str(c)+'\nchar\n')
 return '.ksm\n'+''.join(reversed(commands))+'push X'+s+'X\nsubstr 1 -1\n'+'replace\n'*len(commands)+'emit\n'
