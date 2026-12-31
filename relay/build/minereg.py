def regolith(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not s.startswith('"') and not s.endswith('"\n')
 return 'OUTPUT("'+s[:-1]+'");\n'
wrap={'regolith':regolith}
labels={'regolith':['Regolith','rish-16/Regolith']}
def register(reg):
 reg('regolith','python',['-B','/tools/minereg/run.py'],[('OUTPUT(7 * 6);','42\n'),('OUTPUT(5 + 7);','12\n'),(regolith('a"b\\c\n'),'a"b\\c\n')],'github.com/rish-16/Regolith/tree/053ced67e3a8345d98e7b830f95911ca85497f9d')
