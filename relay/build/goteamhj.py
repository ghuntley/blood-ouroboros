from goteaml import line
def slip(s):
 assert '"' not in s
 return '(println "'+line(s)+'")\n'
wrap={'slip':slip}
labels={'slip':['Slip','dbrabera/slip']}
def register(reg):
 reg('slip','goteamhjslip',[],[('(println (* 6 7))','42\n'),('(println (inc 8))','9\n'),(slip('ab\nc\n'),'ab\nc\n')],'github.com/dbrabera/slip')
