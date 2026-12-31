def everin(s):
 assert s.endswith('\n') and '"' not in s
 return 'log"'+s[:-1]+'",\n'
wrap={'everin':everin}
labels={'everin':['Everin','carameia/everin']}
def register(reg):
 reg('everin','rusteverin',[],[('log 6*7,\n','42\n'),('log"welcome" + " everin",\n','welcome everin\n'),('log: "answer ", (-3+1)*-4;\n','answer 8\n')],'github.com/carameia/everin')
