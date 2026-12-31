def ember(s):
 assert s.isascii() and s.endswith('\n') and '\\n' not in s and not s.endswith('\\\n')
 return 'print!("'+s[:-1].replace('"','\\"')+'");\n'
wrap={'ember':ember}
labels={'ember':['Ember','vasiltop/ember']}
def register(reg):
 reg('ember','teamrusted',[],[('let a = 6 * 7; print! a;','42\n'),('print!("Hi");','Hi\n'),('print!("a\\nb");','a\nb\n')],'github.com/vasiltop/ember')
