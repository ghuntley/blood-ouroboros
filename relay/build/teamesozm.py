def zephdl(s):
 assert s.endswith(' \n')
 def expr(line):
  parts=line.split('"')
  x='"'+parts[0]+'"'
  for p in parts[1:]:
   x='(('+x+' + '+chr(39)+'"'+chr(39)+') + "'+p+'")'
  return x
 return ''.join('print '+expr(line)+'\n' for line in s[:-2].split(' \n'))
wrap={'zephdl':zephdl}
labels={'zephdl':['Zephyr (D. Loscutoff)','dloscutoff/zephyr']}
def register(reg):
 reg('zephdl','python',['-B','/tools/teamesozm/main.py'],[('print 6 * 7','42 \n'),('print "Hi" + "!"','Hi! \n'),(zephdl('a"b \n'),'a"b \n')],'github.com/dloscutoff/zephyr/tree/c26496c4e5da8942198170e61bd9ad6cd3e20ffb')
import teamesozk
def yapluz(s):
 return teamesozk.yapluz(s)[:-1]+' \n'
wrap['yapluz']=yapluz
