import nova31b
D='__INSERT_TABLE__'
class Frame(str):pass
head='The parking lot has 1 rows and 20000000 columns'
def lot(s,start):
 return ''.join(f"There's a car at (1,{i}) \nThe car pays ${ord(c)} to park \n" for i,c in enumerate(s,start))
def table(d,k):return ''.join(lot(d[i:i+32768],1000001+i) for i in range(0,len(d),32768))
def park(s):
 assert s.endswith('\n') and s.isascii() and '\0' not in s
 a,b=s[:-1].split(D);assert max(len(a),len(b))<1000000
 x=Frame(head+' \n'+lot(a,1)+D+lot(b,18000001));x.pieces=a,b;return x
def loop(s,n):
 return 's=`'+s.replace('`','``')+'`;for(i=0;i<s.Length();i+=1){print("There\'s a car at (1,"+('+str(n)+'+i)+")");print("The car pays $"+s.GetAt(i)+" to park");}'
def gm(s):
 if not hasattr(s,'pieces'):return nova31b.emit(s)
 a,b=s.pieces
 return 'print("'+head+'");'+loop(a,1)+loop(D,1000001)+loop(b,18000001)+' \n'
prior={'gamemonkey':gm}
wrap={'park58022':park}
labels={'park58022':['Parking lot','Vehicle motion, occupancy checks and row-ordered character output / C WASI']}
bad={'park58022':head+'\nThe car drives for 2 seconds','gamemonkey':'print('}
def register(reg):
 def extend(k,v,args,t,r):
  reg(k,v,['-B','/tools/sky58022e/gm.py'],t+[('s="AZ";for(i=0;i<s.Length();i+=1){print("n="+s.GetAt(i));}','n=65 \nn=90 \n')],r)
 nova31b.register(extend)
 h='The parking lot has 2 rows and 4 columns\n'
 a="There's a car at (1,1)\n";b="There's a car at (2,3)\n";c="There's a car at (1,2)\n"
 p='The car pays $65 to park\n';q='The car pays $66 to park\n'
 go="The car's speed becomes 1\nThe car drives for 2 seconds\n"
 reg('park58022','sky58022e',[],[(h+a+go+p+c+q,'BA\n'),(h+b+p+a+q,'B\nA\n'),(h+a+'The car rotates clockwise\n'+go.replace('2 seconds','1 seconds')+p+c+q,'B\nA\n')],'esolangs.org/wiki/Parking_lot')
