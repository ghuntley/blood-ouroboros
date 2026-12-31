import json,re
def rouge(s):
 body=json.dumps(s,ensure_ascii=False)
 body=re.sub(r'[^\x00-\x7f]',lambda m:'\\u{'+format(ord(m[0]),'x')+'}',body)
 return '((lambda (&optional (x '+body+')) (identity x)))\n'
wrap={'rouge':rouge}
labels={'rouge':['Rouge','msakai/rouge']}
def register(reg):
 reg('rouge','ruby',['--disable-gems','/tools/rubyrou/main.rb'],[('((lambda (&optional (x 21)) (* x 2)))','42'),('(define a 15) (+ a 3)','18'),(rouge('hi"🐍\\\n'),'hi"🐍\\\n')],'github.com/msakai/rouge')
