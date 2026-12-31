def tfilang(s):
 assert s.endswith('\n')
 return 'idhi data = '+ascii(s[:-1]).replace('(',r'\x28')+'\npaadu_gajaala(data)\n'
def shidiscript(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 return 'printexa '+s
wrap={'tfilang':tfilang,'shidiscript':shidiscript}
labels={'tfilang':['TFILang','amoghpoonakar/tfilang'],'shidiscript':['shidiscript','tonydsoy/shidiscript']}
def register(reg):
 for n,a,b in [('tfilang','idhi x = 6\npaadu_gajaala(x * 7)','aite (False) kaadhu:\n    paadu_gajaala(17)'),('shidiscript','variable integer y 0\nmath mult ii 6 7 y\nprint y','goto right\nprintexa no\nlabel right\nprintexa 17')]:
  t='a"b\\c(\n'
  reg(n,'python',['-B','/tools/pyqt2416b/'+n+'.py'],[(a+'\n','42\n'),(b+'\n','17\n'),(wrap[n](t),t)],'github.com/'+labels[n][1])
