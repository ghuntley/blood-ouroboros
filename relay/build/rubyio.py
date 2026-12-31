import json
def iode(s):
 assert s.endswith('\n') and not s.endswith('\n\n')
 return '(puts '+json.dumps(s[:-1],ensure_ascii=False).replace('#',r'\x23')+')\n'
wrap={'iode':iode}
labels={'iode':['Iode','d11wtq/iode-rb']}
def register(reg):
 reg('iode','ruby',['--disable-gems','/tools/rubyio/main.rb'],[('(puts (* 6 7))','42\n'),('(def x 15) (puts (+ x 12))','27\n'),(iode('hi"🐍\\#{1+1}\n'),'hi"🐍\\#{1+1}\n')],'github.com/d11wtq/iode-rb')
