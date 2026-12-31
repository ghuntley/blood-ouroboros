def scriptol(s):
    assert s.endswith('\n') and s.isascii()
    return "print '"+s[:-1].replace("\\","\\\\").replace("'","\\'").replace("\n","\\n")+"'\n"
wrap={'scriptol':scriptol}
labels={'scriptol':['Scriptol','Independent Scriptol script-mode loops and scalar expressions / CPython WASI']}
controls=[
('int x = 3\nint y = 4\nprint x + y * 2','11\n'),
('for int i in 1 .. 4\n echo i * i\n/for','14916'),
('text who = "Ada"\nprint "Hello", who\necho "Bye $who"','Hello Ada\nBye Ada'),
(scriptol("a'b\n"),"a'b\n")]
def register(reg):
    reg('scriptol','python',['-B','/tools/pulse04c/main.py'],controls,'www.scriptol.com/scriptol/manual.php')
