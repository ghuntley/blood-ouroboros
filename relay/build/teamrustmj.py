from json import dumps
def quartz_mica(s):
 assert s.endswith('\n')
 s=s[:-1]
 return '(print '+dumps(s,ensure_ascii=False)+')\n'
wrap={'quartz_mica':quartz_mica}
labels={'quartz_mica':['Mica (Quartz)','quartz-system/mica']}
def register(reg):
 reg('quartz_mica',"teamrustmj",[],[('(match [6 7] ([?a ?b] (print (* a b))))', '42\n'), ('(print "Hi")', 'Hi\n'), ('(print "a\\nb")', 'a\nb\n')],'github.com/quartz-system/mica')
