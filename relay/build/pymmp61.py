def oilintro(s):
 assert s.endswith('\n')
 n=s.count('\n')
 return ''.join('4\n'+str(3*n+1+i)+'\n11\n' for i in range(n))+'3\n'+s
wrap={'oilintro':oilintro}
labels={'oilintro':['OIL','L3viathan/OIL']}
def register(reg):
 reg('oilintro','python',['-B','/tools/pymmp61/run.py'],[('8\n6\n4\n6\n11\n3\n41\n','42\n'),('9\n6\n4\n6\n11\n3\n41\n','40\n'),(oilintro('Alpha\nBeta\n'),'Alpha\nBeta\n')],'github.com/L3viathan/OIL')
