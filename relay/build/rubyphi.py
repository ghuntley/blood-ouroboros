import teamrustnw
def phi(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 x=teamrustnw.Source('say("'+s[:-1]+'")\n')
 if hasattr(s,'target'): x.target=s.target
 return x
wrap={'phi':phi}
labels={'phi':['Phi','emnl/phi']}
def register(reg):
 reg('phi','ruby',['--disable-gems','/tools/rubyphi/main.rb'],[('say(6 * 7)\n','42\n'),('x = 10\nsay(x + 8)\n','18\n'),(phi('hi🐍\n'),'hi🐍\n')],'github.com/emnl/phi')
def kimchi(s):
 line=teamrustnw.kimchi(s)
 assert line.startswith('print ')
 return r'print `say(\u0022`+'+line[6:].rstrip()+r'+`\u0022)`'+'\n'
