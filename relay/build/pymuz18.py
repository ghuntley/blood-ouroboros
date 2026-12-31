from goteaml import line
def vernacular(s):
 t=line(s)
 assert t and t==t.strip() and '\n' not in t
 return 'print  '+t+'\n'
wrap={'vernacular':vernacular}
labels={'vernacular':['Vernacular','hunterhines34/vernacular']}
def register(reg):
 reg('vernacular','python',['-B','/tools/pymuz18/start.py'],[('add 20 and 22\n','20 + 22 = 42\n'),('repeat 2 times: print "yes"\n','Repeating \'print "yes"\' 2 times:\n  1: yes\n  2: yes\n'),(vernacular('PRINT("abc")\n'),'PRINT("abc")\n')],'github.com/hunterhines34/vernacular')
