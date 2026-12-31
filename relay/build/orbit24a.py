def encode(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '\r' not in s
    return "!ys-0\nsay: '"+s[:-1].replace("'","''")+"'\n"
wrap={'yamlscript':encode}
labels={'yamlscript':['YAMLScript','YAMLScript code mode subset / CPython WASI']}
controls=[
('!ys-0\nx =: 21\nsay: x * 2\n','42\n'),
('!ys-0\neach i (1 .. 3):\n  say: i\n','1\n2\n3\n'),
('!ys-0\ndefn greet(name):\n  say: "Hello, $name!"\ngreet: \'Jim\'\n','Hello, Jim!\n'),
('!ys-0\nprint: \'foo\'\nsay: \'bar\'\n','foobar\n'),
(encode("It's $5.\n"),"It's $5.\n")]
def register(reg):
    reg('yamlscript','python',['-B','/tools/orbit24a/ys.py'],controls,'yamlscript.org/doc/cheat/')
