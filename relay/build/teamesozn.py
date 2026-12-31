def hasnake(s):
 assert s.endswith('\n')
 assert '"' not in s and '\n' not in s[:-1]
 return 'printLn("'+s[:-1]+'")\n' 
wrap={'hasnake':hasnake}
labels={'hasnake':['Hasnake','generot/Hasnake']}
def register(reg):
 reg('hasnake','python',['-B','/tools/teamesozn/main.py'],[('printLn(6 * 7)','42.0\n'),('print("Hello, world")','Hello, world'),(hasnake('hello\n'),'hello\n')],'github.com/generot/Hasnake/tree/bdf58d0c7b820365a96cf9157a6897e7b52d4988')
