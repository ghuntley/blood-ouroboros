import json
def lemon(s):
 assert s.endswith('\n')
 return 'def emit(var x) { print(x); } emit('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'lemon':lemon}
labels={'lemon':['Lemon','Independent Ruby interpreter (function subset)']}
def register(reg):
 s='Hi"🐍\\\n'
 reg('lemon','ruby',['--disable-gems','/tools/rubylem/main.rb'],[('def mul(var a, var b) {print(a*b);} mul(6,7);','42\n'),('var name="abc"; print("Hello",name);','Hello abc\n'),(lemon('hello\n'),'hello\n'),(lemon(s),s)],'github.com/lemon-lang/lemon')
