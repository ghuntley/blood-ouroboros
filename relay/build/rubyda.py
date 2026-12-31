def daisylang(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s and '\r' not in s
 return 'print( "'+s[:-1]+'" )\n'
wrap={'daisylang':daisylang}
labels={'daisylang':['Daisy','cjhuitt/daisylang']}
def register(reg):
 reg('daisylang','ruby',['--disable-gems','/tools/rubyda/main.rb'],[('print( 6 * 7 )','42\n'),('print( "ab" + "cd" )','abcd\n'),(daisylang("hi'🌏\\\n"),"hi'🌏\\\n")],'github.com/cjhuitt/daisylang')
