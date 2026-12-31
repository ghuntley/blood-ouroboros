D='__INSERT_TABLE__'
class Source(str):pass
def literal(i):
 digits=str(i)
 return '0'+digits[0]+''.join('0'+d+'71' for d in digits[1:])+'9'
TABLE=[literal(i) for i in range(256)]
def encode(s):return ''.join(TABLE[b] for b in s.encode())
def locksmith(s):
 x=Source(D.join(map(encode,s.split(D)))+'\n')
 x.target=s
 return x
def tamashii(s):
 v=''.join('\\x%02x'%b if b<32 or b>=127 or b in (34,39,92,96,36,123,125) else chr(b) for b in s.target.encode())
 table='!'.join(TABLE)
 return "kataru '"+v+"'.split('').map((m=>c=>m[c.charCodeAt(0)])('"+table+"'.split('!'))).join('')\n"
wrap={'locksmith':locksmith}
labels={'locksmith':['Locksmith','Local Rust / ConorOBrien-Foxx semantics']}
def register(reg):
 reg('locksmith','teamrustoi',[],[('060739','*'),('080830119','A'),('0605717099','AA'),('035060571901216','AAA'),('0702719','H')],'github.com/ConorOBrien-Foxx/Locksmith')
