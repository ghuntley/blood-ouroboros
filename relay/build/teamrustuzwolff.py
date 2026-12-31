def wolff(s):
 assert s.endswith('\n')
 return 'print "'+s[:-1].replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'";\n'
wrap={'wolff':wolff}
labels={'wolff':['Wolff','Flu/wolff-lang']}
def register(reg):
 reg('wolff','teamrustuzwolff',[],[('print 6*7;', '42\n'),('var x! = 7; print x! + 2;', '9\n'),('print "a" + "b";','ab\n')],'github.com/Flu/wolff-lang')
