import json
prefix='require stdout\n'
def encode(s):
    assert not any(ord(c)<32 and c not in '\n\t\r' for c in s)
    return prefix+'stdout.print('+json.dumps(s,ensure_ascii=False)+')\n'
wrap={'wyvern':encode}
labels={'wyvern':['Wyvern','Local typed Wyvern script subset / CPython WASI']}
controls=[
(prefix+'val add = (x:Int, y:Int) => x + y\nstdout.printInt(add(19,23))\n','42'),
(prefix+'var n:Int = 7\nval scale = (x:Int) => x*n\nn = 6\nstdout.printInt(scale(7))\nstdout.println()\n','42\n'),
(prefix+'val s:String = "Wyvern"\nstdout.print(s.substring(2,5))\nstdout.printInt(s.length())\n','ver6'),
(prefix+'val ok:Boolean = 3*7 == 21 && "hi" < "ho"\nstdout.printBoolean(ok)\n','true'),
(encode('hello, "air"\\\n'),'hello, "air"\\\n')]
def register(reg):reg('wyvern','python',['-B','/tools/orbit36a/main.py'],controls,'github.com/wyvernlang/wyvern/tree/b94853b056ddcfd0cb64cccd4e57f235cdee6b6d')
