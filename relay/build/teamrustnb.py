import json
def smol(s):
 return 'fn main() void { print '+json.dumps(s,ensure_ascii=False)+'; }\n'
wrap={'smol':smol}
labels={'smol':['Smol','lauchimoon/smol']}
def register(reg):
 reg('smol','teamrustnb',[],[('fn main() void { print 6*7; }','42'),('fn main() void { print "Hi"; }','Hi'),('fn main() void { print "a\\nb"; }','a\nb')],'github.com/lauchimoon/smol')
