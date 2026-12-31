def moss(s):
 assert s.endswith('\n')
 b=chr(92)
 return "print('"+s[:-1].replace(b,b+'b').replace("'",b+'q').replace('"',b+'d').replace('\n',b+'n').replace('\r',b+'r')+"')\n"
wrap={'moss':moss}
labels={'moss':['Moss','moss']}
def register(reg):
 reg('moss','teamrustcw',[],[('print(6*7)','42\n'),("print('hi')",'hi\n'),("print('a\\db')",'a"b\n')],'github.com/JohnBSmith/moss')
