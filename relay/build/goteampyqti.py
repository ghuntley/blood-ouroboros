def rapl(s):
 assert s.endswith('\n')
 return '"" + "'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')+'"\n'
def simpleton(s):
 assert s.endswith('\n')
 pieces=[]
 for i,x in enumerate(s[:-1].split("'")):
  if i:pieces.append('"\'"')
  if x:pieces.append("'"+x+"'")
 return '{ print('+' + '.join(pieces)+') }\n'
wrap={'rapl':rapl,'simpleton':simpleton}
labels={'rapl':['RAPL','rayvn-42/RAPL-V2.0'],'simpleton':['Simpleton','Shiranuit/Simpleton']}
def register(reg):
 for n,f,t in [('rapl','rapl',[('2 ^ 5 + 10','42\n'),('if 3 > 2 do "yes" else "no"','yes\n')]),('simpleton','simpleton_run',[('{ a = 6 print(a * 7) }','42\n'),('{ a = 2 while (a > 0) { print(a) a = a - 1 } }','2\n1\n')])]:
  reg(n,'python',['-B','/tools/goteampyqti/'+f+'.py'],t+[(wrap[n]('a"b\nc\\d\'e\n'),'a"b\nc\\d\'e\n')],'github.com/'+labels[n][1])
