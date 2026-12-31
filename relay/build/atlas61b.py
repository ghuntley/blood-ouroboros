def encode(s):
 assert s.endswith('\n')
 return 'print("'+s[:-1].translate({ord(c):'\\u%04x'%ord(c) for c in '"\\\n\r\t{}'})+'")\n'
wrap={'grace':encode}
labels={'grace':['Grace','Independent Grace scalar and interpolation subset / CPython WASI']}
s='abc"\\\n{x}\n'
controls=[('def n = 7\nprint("six times {n} is {6 * n}")','six times 7 is 42\n'),('var x := "Hello"\nx := x ++ " world."\nprint(x)','Hello world.\n'),('var y := 3\ny := y + 1\nprint(y * (y + 1))','20\n'),(encode(s),s)]
def register(reg):
 reg('grace','python',['-B','/tools/atlas61b/grace.py'],controls,'github.com/gracelang/minigrace/tree/1c7e71538ad3c904fad106577458ed41f647bb29')
