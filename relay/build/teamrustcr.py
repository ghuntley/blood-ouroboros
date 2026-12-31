from json import dumps
def evalit(s):
 return 'return '+dumps(s,ensure_ascii=False)+';\n'
wrap={'evalit':evalit}
labels={'evalit':['Evalit','evalit']}
def register(reg):
 reg('evalit','teamrustcr',[],[('return 6 * 7;','42'),('let x = "abc"; return x;','abc'),('fn mul(x, y) { return x*y; } return mul(6,7);','42')],'github.com/zzzdong/evalit')
