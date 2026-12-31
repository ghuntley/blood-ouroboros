def sisi(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join(str(i)+' print "'+v+'"\n' for i,v in enumerate(s[:-1].split('\n'),1))
wrap={'sisi':sisi}
labels={'sisi':['Sisi','dloscutoff/Esolangs / Small Instruction Set Interpreter']}
def register(reg):
 t="ab'\\\ncd\n"
 reg('sisi','python',['-B','/tools/pyqtworldb/sisirun.py'],[('10 set x 6 * 7\n20 print x\n','42\n'),('10 jumpif 1 30\n20 print 0\n30 print 17\n','17\n'),(sisi(t),t)],'github.com/dloscutoff/Esolangs/tree/master/Sisi')
