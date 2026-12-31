def jqlcube(s):
 t=s.replace('%','%%').replace('"','%[1]c').replace(chr(92),'%[2]c').replace('\n','%[3]c')
 return '(sprintf "'+t+'" 34 92 10)\n'
wrap={'jqlcube':jqlcube}
labels={'jqlcube':['JSON Query Language','cube2222/jql']}
def register(reg):
 reg('jqlcube','goteamibjqlcube',[],[('(ifte (lt 4 8) "yes" "no")','yes'),('(eq 1 2)','false\n'),(jqlcube('a"b\\c%\n'),'a"b\\c%\n')],'github.com/cube2222/jql')
