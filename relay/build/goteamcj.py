from goteamce import unquoted
def pocket(s):return unquoted(s)[:-1]+' \n'
def bzscript(s):
 assert s.endswith(' \n') and '"' not in s
 return 'print("'+s[:-2]+'")\n'
wrap={'bzscript':bzscript}
labels={'bzscript':['BzScript','myselfBZ/bzscript']}
def register(reg):
 reg('bzscript','goteamcjbzscript',[],[('fun triple(x) { return x * 3 }\nprint(triple(14))','42 \n'),(bzscript('abc \n'),'abc \n')],'github.com/myselfBZ/bzscript')
