from goteaml import line
def ripplet(s):
 t=line(s)
 assert '"' not in t and '\n' not in t
 return 'print("'+t+'")\n'
wrap={'ripplet':ripplet}
labels={'ripplet':['Ripplet','hsiaosiyuan0/ripplet']}
def register(reg):
 reg('ripplet','goteamgnripplet',[],[('a := 6\nprint(a*7)','42\n'),('a := "ab"\nprint(a)','ab\n'),(ripplet('a b\n'),'a b\n')],'github.com/hsiaosiyuan0/ripplet')
def gad(s):
 t=line(s)
 chars=(34,96,92,123,10,13,133,8232,8233)
 keys=[]
 for k in chars:
  if chr(k) in t:
   key='~Gad'+str(k)+'~'
   assert key not in t
   t=t.replace(chr(k),key)
   keys.append((key,k))
 t='`'+t+'`'
 for key,k in keys:
  t='strings.replace('+t+',`'+key+'`,str(char('+str(k)+')))'
 return 'println('+t+')\n'
