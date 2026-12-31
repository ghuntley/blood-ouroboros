import re
def craftscript(s):
 assert s.endswith('\n')
 chars='\\/"\'\n\t\r&<!|'
 marks={c:'|' if c=='\\' else 'ZZ'+str(ord(c))+'ZZ' for c in chars}
 assert all(marks[c] not in s for c in chars[1:])
 t=re.sub('['+re.escape(chars)+']',lambda m:marks[m[0]],s[:-1])
 expr='"'+t+'"'
 for c in chars:
  marker=marks[c]
  if marker in t:
   expr='(string gsub ! '+expr+',"'+marker+'",(string char ! '+str(ord(c))+'))'
 return 'print ! ('+expr+')\n'
def yasrl(s):
 assert s.startswith('print') and s.endswith('\n') and not any(c in s[:-1] for c in '/\\\n\t') and 'ZZPUBZZ' not in s
 return '/ZZPUBZZ/print/\\print\\ZZPUBZZ'+s[5:]
def toy(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in "'\n&<")
 return "'"+s[:-1]+"'\n"
wrap={'yasrl':yasrl,'toydev':toy,'craftscript':craftscript}
labels={'yasrl':['YASRL','hortencio-main/yasrl'],'toydev':['Toy (devmanso)','devmanso/Toy'],'craftscript':['CraftScript','sty00A4/craftscript']}
def register(reg):
 for n,a,b in [
 ('yasrl',('/a/b//b/c/\\c\\aaa','ccc\n'),('/T/42/\\42\\T','42\n')),
 ('craftscript',('a = 6\nprint ! a * 7\n','42\n'),('print ! (string char ! 65)\n','A\n')),
 ('toydev',("<x>[hello]\n'x'\n",'hello\n'),("<v>[42]\n'v' 'ok'\n",'42\nok\n'))]:
  reg(n,'lua',['/tools/teamluap/'+n+'.lua'],[a,b,(wrap[n]('printabc\n'),'printabc\n')],'github.com/'+labels[n][1])
