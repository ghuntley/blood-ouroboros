from json import dumps
def lana(s):
 return '(print '+dumps(s,ensure_ascii=False)+')\n'
wrap={'lana':lana}
labels={'lana':['Lana','MatheusRich/lana']}
def register(reg):
 reg('lana',"teamrustdx",[],[('(print (* 6 7))', '42'), ('(print "Hi")', 'Hi'), ('(print "a\\nb")', 'a\nb')],'github.com/MatheusRich/lana')
