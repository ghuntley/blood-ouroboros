from goteaml import line
def main(*body):
 return 'class Demo\n    def main is shared\n'+''.join('        '+s+'\n' for s in body)
def cobra(s):
 def literal(t):
  return '"'+t.replace('\\','\\\\').replace('"','\\"').replace('[','\\[').replace('\t','\\t').replace('\r','\\r')+'"'
 return main(*('print '+literal(t) for t in line(s).split('\n')))
wrap={'cobra':cobra}
labels={'cobra':['Cobra','Ouroboros Go (single-main subset)']}
def register(reg):
 reg('cobra','goteamigcobra',[],[(main('a = 4','b = 2 + a * 10','print "answer [b]"'),'answer 42\n'),(main("word = 'Cobra'",'print word + "!"','print (8 - 3) * 7'),'Cobra!\n35\n'),(cobra('a"[7]\\b\nc\n'),'a"[7]\\b\nc\n')],'github.com/gorauskas/cobra-lang/tree/cfa8fe35710dcdd33a3191f2a26fa0711a8014a1')
