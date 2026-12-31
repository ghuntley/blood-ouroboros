def shellbee(s):
 assert s.endswith('\n')
 return 'be out = '+ascii(s[:-1])+'\nDisplay(out)\n'
wrap={'shellbee':shellbee}
labels={'shellbee':['ShellbeeScript','SumanRajput06/ShellbeeScript']}
def register(reg):
 reg('shellbee','python',['-B','/tools/goteampyqtx/shellbee.py'],[('be result = 6 * 7\nDisplay(result)','42\n'),('version()','ShellbeeScript v2.0.0\n'),(shellbee('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/SumanRajput06/ShellbeeScript')
