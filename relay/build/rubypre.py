def premier(s):
 assert '\n' not in s.rstrip('\n') and not s.endswith('\n\n')
 return 'Q1Ln0e\nX'+s
wrap={'premier':premier}
labels={'premier':['Premier','Independent Ruby interpreter (subset)']}
def register(reg):
 reg('premier','ruby',['--disable-gems','/tools/rubypre/main.rb'],[('Y2-n0e\nx','62'),('U2*n0e\nx','20'),(premier('hi🐍\n'),'hi🐍\n')],'github.com/ConorOBrien-Foxx/Premier')
