def stuckkade(s):
 assert s.endswith('\n') and "'" not in s
 return '"'+s[:-1].replace('"',"''")+'"p\n'
labels={'stuckkade':['Stuck (Kade Robertson)','kade-robertson/stuck']}
wrap={'stuckkade':stuckkade}
def register(reg):
 reg('stuckkade','python',['-B','/tools/pyqt2170d/stuck.py'],[('6 7*p','42\n'),('8_+p','16\n'),(stuckkade('a"b\\c\n'),'a"b\\c\n')],'github.com/kade-robertson/stuck')
