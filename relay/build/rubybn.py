def bonsai(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '#' not in s
 return '^:\n$:\n  Stdout::\n    Value: "'+s[:-1]+'"\n'
wrap={'bonsai':bonsai}
labels={'bonsai':['Bonsai','bakineggs/bonsai']}
def register(reg):
 reg('bonsai','ruby',['--disable-gems','/tools/rubybn/main.rb'],[('^:\n  !Foo:\n  +Foo: 42\n','Foo: 42\n'),('^:\n$:\n  Stdout::\n    Value: "ABC"\n    Value: 7\n','ABC7\n'),(bonsai('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/bakineggs/bonsai')
