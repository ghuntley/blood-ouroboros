import teamjsaf,teamesot

def tepping(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and not any(x in s for x in ['#','"','\\','$var(','§§VAR('])
 x=teamjsaf.Program('console.print("'+s[:-1]+'")\n')
 if hasattr(s,'target'): x.target=s.target
 return x

wrap={'tepping':tepping}
labels={'tepping':['Teping','Manofox-br/Tepping']}
def register(reg):
 reg('tepping','ruby',['--disable-gems','/tools/rubytp/main.rb'],[('console.print(35 + 7)','42\n'),('var "x" = 18 console.print("$var(x)")','18\n'),(tepping('hi🐍\n'),'hi🐍\n')],'github.com/Manofox-br/Tepping')

def imba(s):
 line=teamesot.imba(s)
 assert line.startswith("console.log '2/-'")
 return line.replace("console.log '2/-'", "console.log 'console.print('+String.fromCharCode(34)+'2/-'",1).rstrip()+"+String.fromCharCode(34)+')'\n"
