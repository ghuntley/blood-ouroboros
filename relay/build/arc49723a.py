def encode(s):
 return '"'+s.replace('"','"~34~"')+'"x#ioi~0~i=ik}it1{#is1ie\n'
controls=[('"!dlrow ,olleH"ex','Hello, world!'),('~3~~7~-nx','4'),('~6~i~2~*nx','12'),('~65~t1s1px','A'),(encode('a"b\n'),'a"b\n')]
bad='"unfinished'
# registered
wrap={'nqubl':encode}
labels={'nqubl':['Nqubl','Nqubl queued instructions, immediates, multiple stacks and arithmetic subset / CPython WASI']}
def register(reg):reg('nqubl',"python",["-B","/tools/arc49723a.py"],controls,'esolangs.org/w/index.php?title=Nqubl&oldid=94834')
