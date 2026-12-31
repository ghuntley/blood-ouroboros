D='__INSERT_TABLE__'
class Source(str):pass
def letter(b):
 t=int(b**.5+.5)
 return '@'+'i'*t+'s'+'i'*(b-t*t)+'d'*(t*t-b)+'P'
TABLE=[letter(i) for i in range(256)]
def encode(s):return ''.join(TABLE[b] for b in s.encode())
def threevar(s):
 x=Source(D.join(map(encode,s.split(D)))+'\n')
 x.target=s
 return x
def nzr(s):
 v=''.join('\\x%02x'%b if b<32 or b>=127 or b in (34,39,92,96) else chr(b) for b in s.target.encode())
 table='!'.join(TABLE)
 return "nampilin '"+v+"'.split('').map((m=>c=>m[c.charCodeAt(0)])('"+table+"'.split('!'))).join('')\n"
wrap={'threevar':threevar}
labels={'threevar':['3var','Local Rust / LuaGeek2412 spec']}
def register(reg):
 reg('threevar','teamrustoh',[],[('iiiiiiaaaaaaa*w','42'),('iii|[pd]','321'),('ia=(iisw+p)','09'),('iiiiiiiisiP','A'),('iiiaaa*f[aa]o','9')],'https://esolangs.org/w/index.php?title=3var&oldid=100759')
