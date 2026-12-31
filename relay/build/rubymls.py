import re
def missinglisp(s):
 marker='mlsRAWDATA'
 assert marker not in s
 s=s.replace('__INSERT_TABLE__',marker)
 chunks=[]
 for x in re.findall(r'[Q_"]|[^Q_"]+',s):
  while x and x[0] in '"QLJ_0123456789':
   chunks.append('Lprinc_LcodeChar_'+str(ord(x[0]))+'JJ')
   x=x[1:]
  if x:chunks.append('Lprinc_Q'+x.replace(' ','_')+'QJ')
 result=''.join(chunks)
 assert 'Q'+marker not in result
 return result.replace(marker,'__INSERT_TABLE__')+'\n'
wrap={'missinglisp':missinglisp}
labels={'missinglisp':['MissingLisp','jajimajp/missinglisp']}
def register(reg):
 reg('missinglisp','ruby',['--disable-gems','/tools/rubymls/main.rb'],[('Lprinc_Lmult_6_7JJ','42'),('Ldefine_x_3JLprinc_Lif_Llt_x_5J7_8JJ','7'),(missinglisp('JLQ_012 "a🐍\n'),'JLQ_012 "a🐍\n')],'github.com/jajimajp/missinglisp')
