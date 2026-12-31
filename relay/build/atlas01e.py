def emit(s):
    assert s.isascii()
    return 'msg:'+s.replace('"','""').replace(':','":')+':msg;'
wrap={'greg':emit}
labels={'greg':['Greg','Greg named strings and operations / CPython WASI']}
def register(reg):
    reg('greg','python',['-B','/tools/atlas01e.py'],[
      ('m:hey:n:done:m++n-n;','heydone'),
      ('cat+dog++(cat+fox);','catdogcatdogfoxcatdogfox'),
      (emit('a:b"C\n'),'a:b"C\n')],'esolangs.org/wiki/Greg')
