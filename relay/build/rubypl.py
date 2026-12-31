def plang(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
 parts=s[:-1].split('"')
 expr='"'+parts[0]+'"'
 for p in parts[1:]:
  expr+="->concat('\"'->to_string())->concat(\""+p+'")'
 return 'print('+expr+')\n'
wrap={'plang':plang}
labels={'plang':['P-Lang','igorbonadio/p-lang']}
def register(reg):
 reg('plang','ruby',['--disable-gems','/tools/rubypl/main.rb'],[('print(6*7)','42\n'),('foo = [n| n + 1]\nprint(foo(3))','4\n'),(plang('hello"🌏\\\n'),'hello"🌏\\\n')],'github.com/igorbonadio/p-lang')
