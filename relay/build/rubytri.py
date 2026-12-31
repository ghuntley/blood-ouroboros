import json
def trith(s):
 assert s.endswith('\n') and not s.endswith('\n\n')
 return json.dumps(s[:-1],ensure_ascii=False)+' print\n'
wrap={'trith':trith}
labels={'trith':['Trith','trith/trith']}
def register(reg):
 reg('trith','ruby',['--disable-gems','/tools/rubytri/main.rb'],[('6 7 mul print','42\n'),('7 dup add print','14\n'),(trith('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/trith/trith')
