import json
def encode(s):
    assert s.isascii()
    return 'fn main @public case: io.put_chars('+json.dumps(s)+') end\n'
wrap={'efene':encode}
labels={'efene':['Efene','Efene function clauses, immutable bindings and io subset / CPython WASI']}
controls=[
 ('fn fact case 0: 1 case N: N * fact(N - 1) end\nfn main @public case: io.format("~p~n", [fact(5)]) end','120\n'),
 ('fn choose case 0: "zero" case N: "other" end\nfn main @public case: A = choose(0)\nio.format("~s ~s", [A, choose(4)]) end','zero other'),
 ('fn twice case X: X + X end fn main @public case: io.format("~p", [twice(21)]) end','42'),
 (encode('hi "there"\\~\n'),'hi "there"\\~\n')]
def register(reg):
    reg('efene','python',['-B','/tools/pulse58b/efene.py'],controls,'efene.org/language-reference.html')
