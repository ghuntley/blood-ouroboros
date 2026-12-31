import json
def yapl(s):
 assert s.endswith('\n') and 'define' not in s and not s.endswith('\n\n')
 return json.dumps([{'quote':[s[:-1]]}],ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'yapl':yapl}
labels={'yapl':['YAPL','kmarekspartz/yapl']}
def register(reg):
 reg('yapl','ruby',['--disable-gems','/tools/rubyyp/main.rb'],[('[{"define":{"x":42}},"x"]','42\n'),('[{"if":[{"gt":["z","a"]},"hi","bye"]}]','hi\n'),(yapl('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/kmarekspartz/yapl')
