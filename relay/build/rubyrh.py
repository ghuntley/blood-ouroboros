import re
def braingasm(s):
 assert s.endswith('\n')
 escaped=s[:-1].replace('"','".34."')
 escaped=re.sub(r'(?<=[0-9,])\.(?=[a-z])','".46."',escaped)
 return '"'+escaped+'".10.\n'
wrap={'braingasm':braingasm}
labels={'braingasm':['Braingasm','daniero/braingasm']}
def register(reg):
 reg('braingasm','ruby',['--disable-gems','/tools/rubyrh/main.rb'],[('6+7*:','42'),('2+[65.-]','AA'),(braingasm('a"b\n'),'a"b\n'),(braingasm('22.chunk 22.const\n'),'22.chunk 22.const\n')],'github.com/daniero/braingasm')
