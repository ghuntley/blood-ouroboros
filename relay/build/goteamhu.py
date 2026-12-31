from goteaml import line
import goteamhn
D='__INSERT_TABLE__'
def njlang(s):
 return D.join(p.replace('_',chr(92)+'x5f') for p in goteamhn.njlang(s).split(D))
def ocon(s):
 t=line(s)
 assert '_' not in t.replace(D,'') and '\n' not in t
 return 'echo "'+t.replace(' ','_')+'\n'
wrap={'ocon':ocon}
labels={'ocon':['OCON','Gooboogaba/Ocon']}
def register(reg):
 reg('ocon','goteamhuocon',[],[("var 'x '21\nincrement 'x '21\necho $x\n",'42\n'),('echo ~true\n','✅\n'),(ocon('a b\n'),'a b\n')],'github.com/Gooboogaba/Ocon')
