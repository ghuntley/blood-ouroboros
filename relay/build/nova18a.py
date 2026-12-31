def emit(s):
    assert s.isascii() and s.endswith('\n')
    return '<print>'+repr(s[:-1])+'</print>\n'
wrap={'notmarkup':emit}
labels={'notmarkup':['NotMarkup','Local NotMarkup tag interpreter / CPython WASI']}
def register(reg):
    reg('notmarkup','python',['-B','/tools/nova18a/run.py'],[
      ('<var>s = 0</var><loop>for i in range(5):<var>s += i</var></loop><print>s</print>','10\n'),
      ('<var>v = <list>8,2,7</list></var><if>v[1] == 4:<print>0</print></if><if>else:<print>v[-1] * <len>v</len></print></if>','21\n'),
      ('<def>nextc(x):<return><char><ord>x</ord> + 1</char></return></def><print>nextc("A")</print>','B\n'),
      ('<var>x = 3</var><loop>while x > 0:<print>x, end = ""</print><var>x -= 1</var></loop>','321'),
      (emit('Test </print>\n"abc"\\\n'),'Test </print>\n"abc"\\\n')],'esolangs.org/w/index.php?title=NotMarkup&oldid=206791')
