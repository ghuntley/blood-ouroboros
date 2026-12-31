def splice(s):
 assert s.endswith('\n')
 return 'let msg = "'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"\nprint(msg)\n'
wrap={'splice':splice}
labels={'splice':['Splice (Open-Splice)','Open-Splice/Splice']}
def register(reg):
 reg('splice','cmortsplice',[],[('func sq(x){return x*x}\nprint(sq(8))\n','64\n'),('print(6*7)\n','42\n'),(splice('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/Open-Splice/Splice')
