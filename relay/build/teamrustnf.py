def trebek(s):
 assert s.endswith('\n') and '"' not in s
 return '(print "'+s[:-1]+'")\n'
wrap={'trebek':trebek}
labels={'trebek':['Trebek','oneshadab/trebek']}
def register(reg):
 reg('trebek','teamrustnf',[],[('(print (* 6 7))','42\n'),('(print "Hi")','Hi\n'),('(print "a" "b")','ab\n')],'github.com/oneshadab/trebek')
def evalx(s):
 assert s.endswith('\n') and "'" not in s
 return "'"+s[:-1]+"'\n"
def jsonlispdsl(s):
 from json import dumps
 assert s.endswith('\n')
 return dumps(['print',['q',s[:-1]]],ensure_ascii=False,separators=(',',':')).replace("'",r'\u0027')+'\n'
