def safeexpr(s):
 assert chr(39) not in s
 return chr(39)+s+chr(39)+chr(10)
wrap={'safeexpr':safeexpr}
labels={'safeexpr':['safe-expr','safe-expr']}
def register(reg):
 reg('safeexpr','teamrustcc',[],[('6*7','42'),("'Hi'",'Hi')],'github.com/FreeSideNomad/safe-expr')
