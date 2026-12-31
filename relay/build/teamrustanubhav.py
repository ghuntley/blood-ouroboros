def anubhav(s):
 assert s.strip()+'\n'==s and '"' not in s and not (s.startswith('${') and s.endswith('}\n'))
 return 'PRINT "'+s[:-1]+'"\n'
wrap={'anubhav':anubhav}
labels={'anubhav':['Anubhav','anubhavg-icpl/anubhav-lang']}
def register(reg):
 reg('anubhav','teamrustanubhav',[],[('STORE x 42\nPRINT x\n','42\n'),('REPEAT 2 TIMES DO\nPRINT "hi"\nEND\n','hi\nhi\n'),('PRINT "abc\\d\nxyz"\n','abc\\d\nxyz\n')],'github.com/anubhavg-icpl/anubhav-lang')
