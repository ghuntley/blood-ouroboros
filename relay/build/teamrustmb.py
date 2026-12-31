def sag(s):
 assert '"' not in s and s.endswith('\n')
 return 'print("'+s[:-1]+'")\n'
wrap={'sag':sag}
labels={'sag':['Sag','sag-lang-project/sag']}
def register(reg):
 reg('sag','teamrustmb',[],[('print(6 + 7)','13\n'),('print("a" + "b")','ab\n'),('print(true)','true\n')],'github.com/sag-lang-project/sag')
