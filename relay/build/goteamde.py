from goteaml import line
def boilang(s):
 t=line(s)
 assert all(c not in t for c in [' ',']',';',chr(92),chr(10),'"'])
 return 'boi, '+t+' boi'+chr(10)
def dcdb(s):
 assert all(c not in line(s) for c in ['"',chr(9),chr(10),'  ','//'])
 return 'echo '+s
wrap={'boilang':boilang}
labels={'boilang':['Boi-lang','KernelDeimos/boi-lang']}
def register(reg):
 reg('boilang','goteamdeboilang',[],[('boi, [+ A [int 3]] boi','D\n'),(boilang('abc\n'),'abc\n')],'github.com/KernelDeimos/boi-lang')
def compact_golem(s):
 t=line(s)
 tail=''
 for a,b in [('~gq~','"'),('~ga~',"'"),('~gb~',chr(92)),('~gs~',' '),('~gf~','/'),('~gn~',chr(10)),('~gt~',chr(9)),('~gd~',']'),('~gc~',';')]:
  if b not in t:continue
  assert a not in t
  t=t.replace(b,a)
  tail+=".replace('"+a+"',("+str(ord(b))+").toChar())"
 return "println('"+t+"'"+tail+")\n"
