def samilang(s):
 assert s.endswith('\n')
 return 'print "'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')+'"\n'
wrap={'samilang':samilang}
labels={'samilang':['SamiLang','Samiullah-khan-devx/Samilang']}
def register(reg):
 reg('samilang','python',['-B','/tools/goteampyqte/runner.py'],[('func twice(n) { return n * 2 } print twice(21)','42\n'),('n = 3 while n > 0 { print n n = n - 1 }','3\n2\n1\n'),(samilang('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Samiullah-khan-devx/Samilang')
