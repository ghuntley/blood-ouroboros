def stypuff(s):
 assert s.endswith('\n')
 return 'print_ln("'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'")\n'
wrap={'stypuff':stypuff}
labels={'stypuff':['Stypuff','Olho-Team/Stypuff']}
def register(reg):
 reg('stypuff','python',['-B','/tools/goteampyqtf/stypuff.py'],[('print_ln(6 * 7)','42\n'),('if(3 == 3) { print_ln("ok") }','ok\n'),(stypuff('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Olho-Team/Stypuff')
