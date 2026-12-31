def liasis(s):
 assert s.endswith('\n')
 assert '\n' not in s[:-1]
 return 'print "'+s[:-1].replace('"',r'\"')+'"\n' 
wrap={'liasis':liasis}
labels={'liasis':['Liasis','Saegl/liasis']}
def register(reg):
 reg('liasis','python',['-B','/tools/teamesozx/main.py'],[('print 6 * 7','42\n'),('print "a" + "b"','ab\n'),(liasis('Hello "world"\n'),'Hello "world"\n')],'github.com/Saegl/liasis/tree/ebb320f7f75cd0cebf7e6d7e1cb2e85aa21911c0')
