def kelvar(s):
 assert s.endswith('\n')
 return 'print "'+s[:-1].replace('"', '" + str(\'"\') + "')+'"\n'
wrap={'kelvar':kelvar}
labels={'kelvar':['Kelvar','terminalwizard875/Kelvar---systems-programming-language']}
def register(reg):
 reg('kelvar','python',['-B','/tools/pyilw/run.py'],[('print 6 * 7\n','42\n'),(kelvar('a"b\nc\n'),'a"b\nc\n')],'github.com/terminalwizard875/Kelvar---systems-programming-language')
