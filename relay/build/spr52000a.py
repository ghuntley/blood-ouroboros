def emit(s):
 assert s.isascii()
 j=0;t='';first=True
 def letter():return chr(65+j%26)
 for idx,part in enumerate(s.split('"')):
  if idx:
   if first:t+=letter()*34;j+=3;first=False
   t+=letter();j+=8
  if part:t+=letter()+'"'+part+'"';j+=8
 return t+letter()+chr(65+(j-1)%26)+'\n'
cases=[('AAAAAAAAALOOOOOOOOA',''),('A"Hello World!"IH','Hello World!'),('AAAAAAAAALLLLLLLLOAIH','H'),('AAADM','3'),('AADUMV','2')]
bad=[b'A"no',b'AS']

wrap={'letterfuck':emit}
labels={'letterfuck':['Letterfuck','Differential opcode tray and stack VM / C WASI']}
def register(reg):
 reg('letterfuck','spr52000a',[],cases,'esolangs.org/wiki/Letterfuck')
