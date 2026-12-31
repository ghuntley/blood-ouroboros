from goteaml import line
def darc(s):
 assert '"' not in s
 return 'out "'+line(s)+'"\n'
wrap={'darc':darc}
labels={'darc':['Darc','rusher696/darc']}
def register(reg):
 reg('darc','python',['-B','/tools/goteamfz/d.py'],[('assign a 6\nout a*7','42\n'),(darc('abc\n'),'abc\n')],'github.com/rusher696/darc')

def putney(s):
 t=line(s)
 assert '~PN~' not in t
 t=t.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'").replace('"','~PN~').replace('\n',chr(92)+'n')
 return "say(join(chr(34),split('"+t+"','~PN~')))\n"
