import re
def burlesque(s):
 assert s.endswith('\n') and not re.search(r'[^\x20-\x7e\n\r\t]',s)
 return '"'+s[:-1].replace('\\','\\\\').replace('"',"\\'")+'"Q'
wrap={'burlesque':burlesque}
labels={'burlesque':['Burlesque','Scheme stack evaluator']}
def register(reg):
 reg('burlesque','qjs',['--std','--script','/tools/schemefifty/burlesque.js'],[
 ('6 7.*','42\n'),
 ('"abc"J<-QjL[','3\ncba\n'),
 ('"CD""AB"j.+Q','ABCD\n'),
 ('"hello"','"hello"\n'),
 ('123<- 2.-','319\n'),
 (burlesque('xx"\\\nyz\n'),'xx"\\\nyz\n')],
 'github.com/FMNSSun/Burlesque')
