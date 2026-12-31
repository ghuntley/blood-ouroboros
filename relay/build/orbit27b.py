import json
def encode(s):
    return 'system.print('+json.dumps(s,ensure_ascii=False)+');\n'
wrap={'ambienttalk':encode}
labels={'ambienttalk':['AmbientTalk','Local AmbientTalk synchronous prototype subset / CPython WASI']}
controls=[
 ('def Counter := object: { def n := 0; def init(x) { n := x }; def next() { n := n + 1; n } }; def c := Counter.new(41); system.print(c.next()); system.print(Counter.n);','420'),
 ('def p := object: { def x := 6; def scale(k) { self.x * k } }; system.print(p.scale(7));','42'),
 ('def offset := 2; def delta(a,b) { a - b + offset }; system.print(delta(9,4));','7'),
 (encode('A\\B"Q"\nnext\n'),'A\\B"Q"\nnext\n')]
def register(reg):
 reg('ambienttalk','python',['-B','/tools/orbit27b.py'],controls,'soft.vub.ac.be/amop/at/tutorial/objects')
