def kiwikw(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
 return "msg '"+s[:-1].replace("'","'\\''")+"'\n"
wrap={'kiwikw':kiwikw}
labels={'kiwikw':['Kiwi (progwi0)','progwi0/kiwi']}
def register(reg):
 reg('kiwikw','ruby',['--disable-gems','/tools/rubykw/main.rb'],[('set v 6\nmup v 7\nout v\n','42\n'),('def say out a1\nrun say yes\n','yes\n'),(kiwikw("a'🐍$\\\n"),"a'🐍$\\\n")],'github.com/progwi0/kiwi')
