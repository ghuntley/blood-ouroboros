import re
def pokscript(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'println "'+s[:-1]+'"\n'
def nurture(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27').replace('>',r'\x3e')
 text=re.sub(r'(?i)\b(?:true|false|null)\b',lambda m:'\\x%02x'%ord(m[0][0])+m[0][1:],text)
 return "write('"+text+"')\n"
wrap={'nurture':nurture,'pokscript':pokscript}
labels={'nurture':['Nurture','Demonials/Nurture'],'pokscript':['Pok-Script','Sharll-large/Pok-Script']}
def register(reg):
 for n,path,tests in [
  ('nurture','nrun.py',[('x = 6\nwrite(x * 7)\n','42\n'),('loop i in 1..2:\n    write(i)\n','1\n2\n')]),
  ('pokscript','prun.py',[('println * 6 7\n','42\n'),('set a 9\nprintln + a 3\n','12\n')])]:
  reg(n,'python',['-B','/tools/pymmp34/'+path],tests+[(wrap[n]("ab'true->xyz\n"),"ab'true->xyz\n")],'github.com/'+labels[n][1])
