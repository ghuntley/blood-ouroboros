from json import dumps
def lithe(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+');\n'
def jig(s):
 assert s.endswith('\n')
 return 'say '+dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')+'\n'
wrap={'lithe':lithe,'jig':jig}
labels={'lithe':['Lithe','yangming-zhang/lithe'],'jig':['Jig','TheSecondComing123/jig']}
def register(reg):
 for n,f,t in [('lithe','l','fn sq(x){return x*x;} print(sq(6)+6);'),('jig','j','say 6 * 7')]:
  reg(n,'python',['-B','/tools/pyil/'+f+'.py'],[(t,'42\n'),(wrap[n]('seven\n'),'seven\n')],'github.com/'+labels[n][1])
