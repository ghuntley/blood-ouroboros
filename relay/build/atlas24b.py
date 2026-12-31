def encode(s):
    assert s.endswith('\n')
    escape={n:'\\x%02x'%n for n in [*range(32),34,35,92,127]}
    return 'print("'+s[:-1].translate(escape)+'")\n'
wrap={'liquidsoap':encode}
labels={'liquidsoap':['Liquidsoap','Liquidsoap scripting subset / CPython WASI']}
controls=[
('def rec fact(n) = if n == 0 then 1 else n * fact(n-1) end end\nx = fact(5)\nprint("value=#{x}")','value=120\n'),
('user = "dj"\nprint("Current user is " ^ user)','Current user is dj\n'),
('def f(x, y) = 2*x+y end\nprint("#{f(19, 4)}")','42\n'),
('x = 7\nprint(if x < 3 then "A" else "B" end)','B\n'),
(encode('hello "there"\\\n#{x}\n'),'hello "there"\\\n#{x}\n')]
def register(reg):
    reg('liquidsoap','python',['-B','/tools/atlas24b/liquidsoap.py'],controls,'www.liquidsoap.info/doc-2.3.3/language')
