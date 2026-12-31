import sun56035a as n,json,pulse49d
codes={0:''}
for i in range(128):
 for x,t in list(codes.items()):
  for y,c in ((x+1,'你'),(x-1,'吃'),(x*x,'辉')):
   if 0<=y<256 and y not in codes:codes[y]=t+c
def unit(i):return '河'+codes[i]+'猫烧'
def source(s):
 assert s.isascii()
 return n.stage(s,unit,'','\n')
def dynamic(d):return n.encode(d,unit)
def incoming(v):
 body,rules=n.pack(v,';%#&:!?()~_-K')
 q=json.dumps
 return 'var s = '+q(body)+'\n'+''.join('s = s.replace('+q(a)+','+q(b)+')\n' for a,b in rules)+'Print(s)\n'
hosts={'alore':incoming}
wrap={'chi58056':source}
labels={'chi58056':['彳亍','Radical stack, signed arithmetic and loops / C WASI']}
tests={'chi58056':[('河你你你你惊','4'),('海他他耀阳怕吃郴','4321'),('河你海你你行惊烧怕','12'),('河你你你辉吃辉你猫','A')]}
bad={'chi58056':'河阳'}
def register(reg):
 def override(k,v,args,t,r):
  if k=='alore':
   reg(k,v,['-B','/tools/sky58056d.py'],t+[('Print("x..x.".replace("x","yy"))','yy..yy.\n'),('Print("x..x.".replace("x","yy",1))','yy..x.\n')],r)
 pulse49d.register(override)
 reg('chi58056','sky58056d',[],tests['chi58056'],'esolangs.org/w/index.php?title=%E5%BD%B3%E4%BA%8D&oldid=151029')
