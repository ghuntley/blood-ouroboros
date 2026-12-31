from goteaml import line
def sophia(s):
 parts=line(s).split('"')
 assert len(parts)==3
 return '(let a "'+parts[0]+'")(let b "'+parts[1]+'")(let c "'+parts[2]+'")(println \'{a}"{b}"{c}\')\n'
wrap={'sophia':sophia}
labels={'sophia':['Sophia','Brugarolas/Sophia-lang']}
def register(reg):
 reg('sophia','goteamhesophia',[],[('(println (* 6 7))','42\n'),('(let m "world") (println \'hello {m}\')','hello world\n'),(sophia('a"b"c\n'),'a"b"c\n')],'github.com/Brugarolas/Sophia-lang')
