def kidslang(s):
 assert s.startswith(' ') and s.endswith('\n') and len(s.split())==1
 return 'say'+s
wrap={'kidslang':kidslang}
labels={'kidslang':['KidsLang','UperscuzziSchoolAcc/KidsLang-Interpreter']}
def register(reg):
 reg('kidslang','python',['-B','/tools/pyilm/run.py'],[('say 6 * 7\n',' 42\n'),('repeat 2\nsay hi\nend\n',' hi\n hi\n')],'github.com/UperscuzziSchoolAcc/KidsLang-Interpreter')
