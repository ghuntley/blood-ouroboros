from json import dumps
def smallming_qs(s):
 assert s.endswith('\n')
 s=s[:-1]
 return 'print '+dumps(s,ensure_ascii=False)+'\n'
wrap={'smallming_qs':smallming_qs}
labels={'smallming_qs':['QS (SmallMing6675)','SmallMing6675/interpreter']}
def register(reg):
 reg('smallming_qs',"teamrustml",[],[('mul = fn x y -> x * y\nprint (mul 6 7)', '42\n'), ('print "Hi"', 'Hi\n'), ('print "a\\nb"', 'a\nb\n')],'github.com/SmallMing6675/interpreter')
