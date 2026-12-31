def emit(s):
    assert s.isascii() and s.endswith('\n')
    return 'print('+repr(s[:-1])+')\n'
wrap={'adorad':emit}
labels={'adorad':['Adorad','Local Adorad typed-function subset / CPython WASI']}
def register(reg):
    reg('adorad','python',['-B','/tools/comet18a/run.py'],[
        ('func main() {\n print(add(77, 33))\n}\nfunc add(Int x, Int y) -> Int { return x + y }','110\n'),
        ('mutable sum = 0\nfor i in 0 .. 6 {\n sum = sum + i\n}\nprint(sum)','15\n'),
        ('func f(Int x) -> Int {\n if x <= 1 {return 1}\n return x * f(x-1)\n}\nprint(f(5))','120\n'),
        ('name = "May"\nprint(f"Hello, {name}!")\nprint(name.len)','Hello, May!\n3\n'),
        (emit('unescaped " #{} \\\n\n'),'unescaped " #{} \\\n\n')],'github.com/adorad/adorad/tree/33acfbfb439b0c992ccc9426f482c0b68400e8d6')
