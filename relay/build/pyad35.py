def catscript(s):
 assert s.endswith('\n')
 literal=s[:-1].encode('unicode_escape').decode('ascii').replace('"','\\"').replace("'",'\\x27')
 return 'lt msg = "'+literal+'"\nPrintln(msg)\n'
wrap={'catscript':catscript}
labels={'catscript':['CatScript','voidwyrm-2/CatScript']}
def register(reg):
 reg('catscript','python',['-B','/tools/pyad35/run.py'],[('lt x = 6\nPrintln(x * 7)','42\n'),('lt s = "ABC"\nPrintln(Lower(s))','abc\n'),(catscript('a"b\'c\\d\nx//null\n'),'a"b\'c\\d\nx//null\n')],'github.com/voidwyrm-2/CatScript')
