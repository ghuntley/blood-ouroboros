import json
def emit(s):
    assert s.endswith('\n') and '{' not in s and '}' not in s
    return 'IO.Std.write_line('+json.dumps(s[:-1])+')'
wrap={'ghul':emit}
labels={'ghul':['Ghul','ghul script integer and text subset / CPython WASI']}
controls=[('let x = 6 * 7\nIO.Std.write_line("score: {x}")','score: 42\n'),('use IO.Std.write_line\nlet x = "hello"\nwrite_line(x.length)\nwrite_line(x)','5\nhello\n'),(emit('Type "test".\n'),'Type "test".\n')]
def register(reg):
    reg('ghul','python',['-B','/tools/pulse44c/main.py'],controls,'ghul.dev/syntax')
