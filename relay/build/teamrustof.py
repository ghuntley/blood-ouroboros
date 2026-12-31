def lang0(s):
 assert '"' not in s and s.endswith('\n')
 import teamrustoe
 x=teamrustoe.Source('(println "'+s[:-1]+'")\n')
 x.target=s.target
 return x
wrap={'chaylang0':lang0}
labels={'chaylang0':['lang-0','chayleaf/lang-dev']}
def register(reg):
 reg('chaylang0','teamrustof',[],[('(print (+ 40 2))','42'),('(print (* 6 7))','42'),('(println "hello")','hello\n'),('(define x 3) (print (+ x 4))','7')],'github.com/chayleaf/lang-dev')
def ken(s):
 import teamrustoe
 return "print('(println \"'+"+teamrustoe.ken(s)[6:-2]+"+'\")')\n"
