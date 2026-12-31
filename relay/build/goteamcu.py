from goteaml import line
def gfoo(s):
 quote=' '+chr(92)+chr(39)+chr(34)+' '
 return 'say(['+quote.join('"'+t+'"' for t in line(s).split('"'))+'])\n'
wrap={'gfoo':gfoo}
labels={'gfoo':['gfoo','codr7/gfoo']}
def register(reg):
 reg('gfoo','goteamcugfoo',[],[('say(35 +(7))','42\n'),(gfoo('a"b\n'),'a"b\n')],'github.com/codr7/gfoo')
