from json import dumps
def omnia(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'display '+dumps(s,ensure_ascii=False)+'\n'
wrap={'omnia':omnia}
labels={'omnia':['Omnia','realayandas/omnia']}
def register(reg):
 reg('omnia',"teamrusthy",[],[('set a to 6 evolve a to a * 7 display a', '42\n'), ('display "Hi"', 'Hi\n'), ('display "a\\nb"', 'a\nb\n')],'github.com/realayandas/omnia')
