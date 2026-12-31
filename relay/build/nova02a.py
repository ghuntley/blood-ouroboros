import json
def encode(s):return 'let relay = {payload = '+json.dumps(s,ensure_ascii=False)+'} in relay.payload\n'
wrap={'expresso':encode}
labels={'expresso':['expresso','Lazy lambda calculus and records / CPython WASI']}
def register(reg):
 reg('expresso','python',['-B','/tools/nova02a/expresso.py'],[
 ('let sqmag = r -> r.x*r.x + r.y*r.y in sqmag {x = 3, y = 4}\n','25'),
 ('let f = x y -> x in f ("ab" <> "cd") (error "ignored")\n','abcd'),
 ('let r = {x = 3}; s = {y = 4 | r} in s.x + s.y\n','7'),
 ('let twice = f x -> f (f x) in twice (t -> t * 2) 7\n','28'),
 (encode('abc"\\é\n'),'abc"\\é\n')],'https://github.com/willtim/Expresso/tree/727e93be3c205bc73b718a391fa58012e3e3d709')
