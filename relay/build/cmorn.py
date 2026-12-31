def quixil(s):
 assert s.endswith('\n') and '"' not in s and '$' not in s
 return 'print("'+s[:-1]+'");\n'
wrap={'quixil':quixil}
labels={'quixil':['Quixil','shaiq-dev/quixil']}
def register(reg):
 reg('quixil','cmornquixil',[],[('print("ok"*3);\n','okokok\n'),('print("sum=$(35+7)");\n','sum=42\n'),(quixil("a'b\nc\\d\n"),"a'b\nc\\d\n")],'github.com/shaiq-dev/quixil')
def tusl(s):
 t=s
 delim=chr(96)
 for n in [96,34,36]:
  t=t.replace(chr(n),delim+' type '+str(n)+' emit '+delim)
 return delim+t+delim+' type\n'
