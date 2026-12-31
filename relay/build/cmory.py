def rubel(s):
 assert '"' not in s
 return 'use io\nprint("'+s+'")\n'
def vongsprache(s):
 v=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'bidde drucke mit ("'+v+'")\n'
wrap={'rubel':rubel,'vongsprache':vongsprache}
labels={'rubel':['Rubel','DrkWithT/Toy_Language'],'vongsprache':['Vongsprache','Arc676/Vongsprache']}
def register(reg):
 reg('rubel','cmoryrubel',[],[('use io\nprint(6*7)\n','42'),('use io\nprintln(5+3)\n','8\n'),(rubel("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/DrkWithT/Toy_Language')
 reg('vongsprache','cmoryvongsprache',[],[('bidde drucke mit (6 mal 7)\n','42'),('bidde drucke mit (5 plus 3)\n','8'),(vongsprache('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Arc676/Vongsprache')
def jstar(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('"',"'+ascii(34)+'")
 return "import __core__.std for ascii\nvar text = '"+t+"'\nprint(text)\n"
