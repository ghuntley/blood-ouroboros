import json
wrap={'xur':lambda s:'fn main() -> str { '+json.dumps(s)+' }'}
labels={'xur':['Xur','xur 0.2.0 VM']}
def register(reg):
 reg('xur','teamrustah',[],[('fn main() -> i64 { 6 * 7 }','42'),('fn main() -> str { "Yo" }','Yo')],'github.com/pigeonhands/xur')
