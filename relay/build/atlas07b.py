import json
def reia(s):
    assert s.isascii() and '#{' not in s
    return json.dumps(s)+'.print()\n'
wrap={'reia':reia}
labels={'reia':['Reia','Reia pattern-matched functions and builtins subset / CPython WASI']}
controls=[
('module F\n def fib(0)\n 0\n end\n def fib(1)\n 1\n end\n def fib(n)\n fib(n-1)+fib(n-2)\n end\nend\nn = 9\n"fib(#{n}): #{F.fib(n)}".puts()\n','fib(9): 34\n'),
('v = [67,66,65]\nv.reverse().to_string().puts()\n','ABC\n'),
('x = "hello!".chop().capitalize()\nx.print()\nx.length().to_s().puts()\n','Hello5\n'),
('a = 6\na = a * 7\na.to_s().puts()\n','42\n'),
(reia('a"b\\c\n'),'a"b\\c\n')]
def register(reg):
    reg('reia','python',['-B','/tools/atlas07b/reia.py'],controls,'github.com/tarcieri/reia/tree/77b8b5603ae5d89a0d8fc0b3e179ef052260b5bf')
