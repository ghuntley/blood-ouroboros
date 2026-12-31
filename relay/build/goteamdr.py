from goteaml import line
def osic(s):
 t=line(s)
 assert not any(x in t for x in [chr(92)+'n',chr(92)+'t','//_include'])
 return "println('"+t.replace("'",'''\'+"\'"+\'''')+"')\n"
wrap={'osic':osic}
labels={'osic':['OSIC','osiclang/compiler']}
def register(reg):
 reg('osic','goteamdrosic',[],[('let n = 6\nprintln(n * 7)','42\n'),(osic("a'b\n"),"a'b\n")],'github.com/osiclang/compiler')
