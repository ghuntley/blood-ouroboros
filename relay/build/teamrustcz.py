from json import dumps
def osyris(s):
 assert s.endswith('\n')
 return '(print '+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'osyris':osyris}
labels={'osyris':['Osyris','osyris']}
def register(reg):
 reg('osyris','teamrustcz',[],[('(print (* 6 7))','42\n'),('(print "hi")','hi\n'),("(def 'x 14) (print (+ x x x))",'42\n')],'github.com/mortie/osyris')
