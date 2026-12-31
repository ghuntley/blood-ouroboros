from json import dumps
def roth(s):
 return ''+dumps(s,ensure_ascii=False)+' print 0 exit\n'
wrap={'roth':roth}
labels={'roth':['Roth','sqyyy-jar/roth']}
def register(reg):
 reg('roth',"teamrustit",[],[('6 7 * print 0 exit', '42'), ('"Hi" print 0 exit', 'Hi'), ('"a\\nb" print 0 exit', 'a\nb')],'github.com/sqyyy-jar/roth')
