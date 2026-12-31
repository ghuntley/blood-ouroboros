def mambapy(s):
 return 'say "'+s.encode('unicode_escape').decode('ascii').replace('"',r'\x22')+'";\n'
wrap={'mambapy':mambapy}
labels={'mambapy':['Mamba (Mateli)','maldoinc/mamba']}
def register(reg):
 reg('mambapy','python',['-B','/tools/minemamba/run.py'],[('say 6 * 7;\n','42'),('say "a",2,"b";\n','a2b'),(mambapy('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/maldoinc/mamba/tree/d11974b916dc672067123823dfbc66ce51c66f61')
