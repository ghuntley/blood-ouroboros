def q4(s):
 return '"'+s.replace('"','",34"')+'"\n'
def tttl(s):
 v=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'printf("%s","'+v+'")\n'
wrap={'q4':q4,'tttl':tttl}
labels={'q4':['q4','CCurl/q4'],'tttl':['TTtL','asxalex/TTtL']}
def register(reg):
 reg('q4','cmorafq4',[],[('6*7..\n','42'),('A:5 A+3..\n','8'),(q4('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/CCurl/q4')
 reg('tttl','cmoraftttl',[],[('printf("%d",6*7)\n','42'),('x = 5 printf("%d", x + 3)\n','8'),(tttl('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/asxalex/TTtL')
