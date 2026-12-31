import re
def macaroni(s):
 assert s.isascii()
 return ' '.join('print wrap '+str(ord(t)) if t in ('"','\n') else 'print "'+t+'"' for t in re.split(r'(["\n])',s) if t)+'\n'
wrap={'macaroni':macaroni}
labels={'macaroni':['Macaroni','tckmn/macaroni-lang (core subset)']}
def register(reg):
 reg('macaroni','teamrustny',[],[('print wrap multiply 6 7','*'),('print concat "ab" "cd"','abcd'),('print wrap add 32 33','A'),('print "Hello" print wrap 10','Hello\n')],'github.com/tckmn/macaroni-lang')
