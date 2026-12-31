def natscript(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22')
 return 'print "'+text+'"\n'
wrap={'natscript':natscript}
labels={'natscript':['Natscript','rbaltrusch/natscript']}
def register(reg):
 reg('natscript','python',['-B','/tools/pymmp20/run.py'],[('set x to 7\nmultiply x by 6\nprint x\n','42\n'),('set name to "hello"\nprint name\n','hello\n'),(natscript('a"b\n'),'a"b\n')],'github.com/rbaltrusch/natscript')
