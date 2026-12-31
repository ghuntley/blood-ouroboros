from json import dumps
def minipl(s):
 return 'print '+dumps(s,ensure_ascii=False)+';\n'
wrap={'minipl':minipl}
labels={'minipl':['Mini-PL','paavohuhtala/MiniPL-RS']}
def register(reg):
 reg('minipl',"teamrustkh",[],[('var i : int; var a : int := 0; for i in 1..6 do a := a + 7; end for; print a;', '42'), ('print "Hi";', 'Hi'), ('print "a\\nb";', 'a\nb')],'github.com/paavohuhtala/MiniPL-RS')
