def mova(s):
 assert '"' not in s and s.endswith('\n')
 return 'println("'+s[:-1]+'")\n'
wrap={'mova':mova}
labels={'mova':['Mova','upyrov/mova']}
def register(reg):
 reg('mova','teamrustdr',[],[('println(6*7)','42\n'),('println("Hi")','Hi\n'),('println("a\nb")','a\nb\n')],'github.com/upyrov/mova')
def raku_outer(s):
 assert '#~#' not in s
 return "print '"+s.replace('\\','\\\\').replace("'","\\'").replace('"','#~#')+"'.subst('#~#',chr(34),:g);\n"
wrap['raku']=raku_outer
