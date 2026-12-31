import compactcsl
def forest(s):
    assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
    return 'main = "'+s[:-1]+'"\n'
def excel(s):
    assert s.startswith('main = "') and s.endswith('"\n')
    expr=compactcsl.formula(s[8:-2]+'\n')[:-1]
    return '"main = "&CHAR(34)&'+expr+'&CHAR(34)\n'
wrap={'forestlang':forest}
labels={'forestlang':['forest-lang','Forest .tree functional expression and case interpreter / CPython WASI']}
negative=('main :: Int\nmain = "hello"\n','annotation mismatch')
def register(reg):
 reg('forestlang','python',['-B','/tools/nova13b/forest.py'],[
 ('fib :: Int -> Int\nfib i =\n  case i of\n    0 -> 1\n    1 -> 1\n    n -> fib (i - 2) + fib (i - 1)\nmain :: Int\nmain = fib 10\n','89\n'),
 ('add :: Int -> Int -> Int\nadd x y = x + y\nmain = add 12 (6 * 5)\n','42\n'),
 ('hello name = "Hello " ++ name ++ "!"\nmain = hello "Forest"\n','Hello Forest!\n'),
 (forest('test#raw\\data\n'),'test#raw\\data\n')
 ],'github.com/forest-lang/forest-compiler/tree/5faccbb59f35be0845ed5ca0b840cb6e9f973ad9')
