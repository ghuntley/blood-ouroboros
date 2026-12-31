def nem(s):
 assert chr(92) not in s and '\r' not in s
 return 'print("'+s.replace('"',chr(92)+'"').replace('\n',chr(92)+'n')+'")\n'
wrap={'nem':nem}
labels={'nem':['Nem','NemanjaMiric/nem-language']}
def register(reg):
 reg('nem','python',['-B','/tools/pymmp4/nerun.py'],[('print(6 * 7)\n','42'),('print("ab" + "cd")\n','abcd'),(nem('a"b\n'),'a"b\n')],'github.com/NemanjaMiric/nem-language')
