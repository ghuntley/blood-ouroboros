def nope(s):
 assert s.endswith('\n')
 return 'print "' + s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')+'"\n'
wrap={'nopescript':nope}
labels={'nopescript':['Nope','fvdsn/nope 0.1.4']}
def register(reg):
 reg('nopescript','teamrustnope',[],[('print (6 * 7)','42\n'),('let gain = 4\nprint (gain + 9)','13\n'),(nope('a"b\\c\nd\n'),'a"b\\c\nd\n')],'github.com/fvdsn/nope')
