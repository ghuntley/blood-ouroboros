def mothertongue(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '”' not in s
 return 'लिखो(“'+s[:-1]+'”)\n'
wrap={'mothertongue':mothertongue}
labels={'mothertongue':['MotherTongue','Jaidevstudio/MotherTongue']}
def register(reg):
 reg('mothertongue','python',['-B','/tools/pymmp41/run.py'],[('चर संख्या = 6\nलिखो(संख्या * 7)\n','42\n'),('अगर 5 > 2:\n    लिखो("yes")\n','yes\n'),(mothertongue('a"b\\n\n'),'a"b\\n\n')],'github.com/Jaidevstudio/MotherTongue')
