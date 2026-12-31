def reng(s):
 assert s.isascii()
 return '"'+s.replace('"','"Y"').replace('\n','"A"')+'"rlq~o5h\n'
wrap={'reng':reng}
labels={'reng':['Reng','ConorOBrien-Foxx/Reng / QuickJS']}
tests=[('67*n~','42'),('"abc"ooo~','cba')]
def register(reg):
 reg('reng','qjs',['--std','--script','/tools/teamjsmineqtq-reng.js'],tests,'github.com/ConorOBrien-Foxx/Reng/tree/e0c48917a6fbff15c73c7f3ba916758113629a0e')
