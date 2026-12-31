import teamesoyj
def stackred(s):
 return teamesoyj.stackred(s).replace('\n',' \n')
def pobrelang(s):
 assert s.endswith(' \n') and '\t' not in s
 lines=s.splitlines()
 assert all(' '.join(line.split())+' '==line for line in lines)
 return ''.join('scream '+line[:-1]+'\n' for line in lines)
wrap={'stackred':stackred,'pobrelang':pobrelang}
labels={'pobrelang':['PobreLang','Pobre-da-Silva/pobrelang']}
def register(reg):
 reg('pobrelang','python',['-B','/tools/teamesoyk/main.py'],[('scream Hello world!\n','Hello world! \n'),('sprint PobreLang/go\nscream bad\nstamp PobreLang/go\nscream ok\n','ok \n')],'github.com/Pobre-da-Silva/pobrelang/tree/36f59b2bf90b7ef59047cedb636c5f532c222779')
