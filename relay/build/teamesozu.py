def truck(s):
 assert '\n' not in s and '"' not in s
 return "use io io.print('"+s+"')\n" 
wrap={'truck':truck}
labels={'truck':['Truck','tarptaeya/Truck']}
def register(reg):
 reg('truck','python',['-B','/tools/teamesozu/main.py'],[('use io io.print(6 * 7)','42'),('use io x = 39 io.print(x + 3)','42'),(truck('hello'),'hello')],'github.com/tarptaeya/Truck/tree/13bd6d2ee7424d967c0b10b525346273e3098c36')
import teamesozp
def abstracttw(s):
 return teamesozp.abstracttw(s).rstrip('\n')
wrap['abstracttw']=abstracttw
