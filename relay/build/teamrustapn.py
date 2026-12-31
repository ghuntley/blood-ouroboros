def apn(s):
 parts=s.split('"')
 assert all((len(x)-len(x.rstrip('\\')))%2==0 for x in parts)
 return '"'+parts[0]+'"'+''.join(' \'"\' append "'+x+'" concat' for x in parts[1:])+'\n'
wrap={'apn':apn}
labels={'apn':['Array Polish Notation','lavoiecsh/apn']}
def register(reg):
 reg('apn','teamrustapn',[],[('6 7 *','42'),('3 4 < "yes" "no" if','yes'),('''"abc" '"' append "def" concat''','abc"def')],'github.com/lavoiecsh/apn')
