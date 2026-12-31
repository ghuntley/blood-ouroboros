def checklang(s):
 assert s.endswith('\n')
 return ''.join('"'+line.replace('\\','\\\\').replace('"',r'\"')+'"o<' for line in s[:-1].split('\n'))+'\n'
wrap={'checklang':checklang}
labels={'checklang':['Check','Reconcyl/eso/check']}
def register(reg):
 reg('checklang','python',['-B','/tools/pymmp65/run.py'],[('>6>7*p<\n','42\n'),('"test"_o<\n','tset\n'),(checklang('A"b\\c\nDE\n'),'A"b\\c\nDE\n')],'github.com/Reconcyl/eso/tree/40c63edc34a7f3f2b5fe624e2078f90a1d82ba95/check')
