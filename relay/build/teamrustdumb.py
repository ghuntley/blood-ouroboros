def dumb(s):
 assert '"' not in s and s.endswith('\n') and s.isascii()
 return '"'+s[:-1]+'" puts\n'
wrap={'dumb':dumb}
labels={'dumb':['Dumb','lluuiizz/Dumb-Programming-Language']}
def register(reg):
 reg('dumb','teamrustdumb',[],[('6 7 * print\n','42\n'),('5 dup + print\n','10\n'),('"Hello!" puts\n','Hello!\n')],'github.com/lluuiizz/Dumb-Programming-Language')
def quoted(s):
 assert s.endswith('\n')
 return "'"+s[:-1].replace("'","'+\"'\"+'")+"'"
def yeti(s):return 'println('+quoted(s)+');\n'
