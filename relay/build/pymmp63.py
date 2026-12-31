def oats(s):
 return '"'+s.replace('\\','\\\\').replace('"',r'\"').replace('\n',r'\n')+'"⌃\n'
wrap={'oats':oats}
labels={'oats':['OΔTS','Oderjunkie/oats']}
def register(reg):
 reg('oats','python',['-B','/tools/pymmp63/run.py'],[('6 7·⌃\n','42'),('7⌥+⌃\n','14'),(oats('Alpha "a"\\n\nGamma\n'),'Alpha "a"\\n\nGamma\n')],'github.com/Oderjunkie/oats')
