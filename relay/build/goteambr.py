from goteaml import line
def ell(s):
 t=line(s)
 assert '@@Q' not in t and '@@B' not in t
 t=t.replace('"','@@Q').replace('\\','@@B')
 return '(println (join (split (join (split "'+t+'" "@@Q") (to-string (to-character 34))) "@@B") (to-string (to-character 92))))\n'
def pcalc(s):
 assert '\\' not in s
 return 'write("'+s.replace('"','\\"')+'")\n'
wrap={'ell':ell,'pcalc':pcalc}
labels={'ell':['Ell','boynton/ell'],'pcalc':['Calc','paulsonkoly/calc']}
def register(reg):
 reg('ell','goteambrell',[],[('(println (* 6 7))','42\n'),(ell('a"b\\c\n'),'a"b\\c\n')],'github.com/boynton/ell')
 reg('pcalc','goteambrpcalc',[],[('write(6*7)','42'),(pcalc('a"b\n'),'a"b\n')],'github.com/paulsonkoly/calc')
