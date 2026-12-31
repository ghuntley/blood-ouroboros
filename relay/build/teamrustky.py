from json import dumps
def haribote(s):
 assert '"' not in s and r'\n' not in s and s.isascii()
 return 'print "'+s+'";\n' 
wrap={'haribote':haribote}
labels={'haribote':['Haribote','tamaroning/haribote-lang']}
def register(reg):
 reg('haribote',"teamrustky",[],[('a = 7; print a*6;', '42'), ('print "Hi";', 'Hi'), ('print "a\\nb";', 'a\nb')],'github.com/tamaroning/haribote-lang')
