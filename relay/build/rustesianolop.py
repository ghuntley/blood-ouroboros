import minerht, teamrustx

def emit(c):
 return str(ord(c)**2)+" >sqr "

def esianolop(s):
 x=teamrustx.Generated(s,emit)
 result=str.__new__(teamrustx.Generated,x+'\n')
 result.target=s
 return result

def latte(item):
 src=minerht.latte(item.target+'\n')
 assert src.startswith('print(') and src.endswith(')\n')
 return "print((string.gsub("+src[6:-2]+r" ,'.',(c)->{string.byte(c)*string.byte(c)..' >sqr '})))"+'\n'

teamrustx.encoders['esianolop']=emit
wrap={'esianolop':esianolop,'latte':latte}
labels={'esianolop':['Esianolop','Cypooos/esianolop']}
def register(reg):
 reg('esianolop','rustesianolop',[],[
  ('30 35 + 66 >~','ABB'),
  ('4900 sqr 10','F\n'),
  ('2 6 pow 1 >+ 67 1 >-','AB'),
  ('66 <65 68 1 >-','ABC')
 ],'github.com/Cypooos/esianolop')
