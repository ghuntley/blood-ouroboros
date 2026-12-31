def rqlisp(s):
 assert s.endswith('\n') and not s.endswith('\n\n')
 return '(print "'+s[:-1].replace('"',chr(92)+'"')+'")\n'
wrap={'rqlisp':rqlisp}
labels={'rqlisp':['Rqlisp','fimmtiu/rqlisp']}
def register(reg):
 reg('rqlisp','ruby',['--disable-gems','/tools/rubyrr/main.rb'],[('(print (+ 35 7))','42\n'),('(set x 3) (print x)','3\n'),(rqlisp('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/fimmtiu/rqlisp')
