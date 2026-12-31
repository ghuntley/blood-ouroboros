import json
def encode(t):
    assert t.isascii()
    return 'local msg = '+json.dumps(t)+'\nio.write(msg)\n'
wrap={'clue':encode}
labels={'clue':['Clue','Independent Clue imperative subset with lexical blocks / CPython WASI']}
controls=[('local n = 1\nwhile n < 5 { n += 1\n print(n) }','2\n3\n4\n5\n'),('global x = 6\nif x == 6 { print(x*7) } else {print(0)}','42\n'),('local s = "abc"\nif 2 > 1 {local s = "xyz"\nio.write(s)}\nprint(s .. "!")','xyzabc!\n'),(encode('a\n"\\'),'a\n"\\')]
def register(reg):reg('clue','python',['-B','/tools/comet16c/clue.py'],controls,'github.com/ClueLang/Clue/tree/78ce10c1d7a985b294ce7d08ef03565cc956e3c1')
