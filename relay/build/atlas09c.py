def potion(s):
 return "'"+s.replace("'","''")+"' print\n"
wrap={'potion':potion}
labels={'potion':['Potion','Potion message and closure subset / CPython WASI']}
ref='github.com/perl11/potion/tree/7ec4218bb2a021e5301134d0d26890cb5837e62d'
tests=[('5 times: "Odelay!" print.\n','Odelay!'*5),('add = (x, y): x + y.\nadd(2, 4) string print\n','6'),('4 times(i): i string print.\n','0123'),('x = "cat"\nx length string print\n','3'),(potion('a"b\'c\nd\\e\n'),'a"b\'c\nd\\e\n')]
def register(reg):
 reg('potion','python',['-B','/tools/atlas09c/potion.py'],tests,ref)
