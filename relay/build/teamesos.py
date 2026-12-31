def euro(s):
 assert s.endswith('\n')
 lines=[]
 for line in s[:-1].split('\n'):
  assert line.rstrip()==line
  lines.extend(['€v gleich '+line,'afficher €v','afficher NETHERLANDS'])
 return '\n'.join(lines)+'\n'
wrap={'eurolang':euro}
labels={'eurolang':['€ language','alexisLefebvre/euro-language']}
def register(reg):
 reg('eurolang','python',['-B','/tools/teamesos/main.py'],[('€n gleich 3\nmientras €n topogleich 1\nafficher €n\nodejmowanie €n\nsartneim\n','321'),(euro('Hello  World!\nnewline\n'),'Hello  World!\nnewline\n')],'github.com/alexisLefebvre/euro-language/tree/10b62390321a0ee30a6cc9ea3d9acd17e7f0dbc7')
