def klong(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '.p("'+s[:-1].replace('"','""')+'")\n'
wrap={'klong':klong}
labels={'klong':['Klong','KlongPy 0.3.44 with WASI scalar backend']}
def register(reg):
 reg('klong','python',['-B','-Wignore::SyntaxWarning','/tools/pyilaz/run.py'],[('.p(6*7)\n','42\n'),(klong('MiX "Ed"\n'),'MiX "Ed"\n')],'pypi.org/project/klongpy/0.3.44/')
