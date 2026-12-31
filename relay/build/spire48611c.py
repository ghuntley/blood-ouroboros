def source(s):
    assert '"' not in s and '\n' not in s
    return '"'+s+'".|'
wrap={'truera11':source}
labels={'truera11':['True (Ractangle)','Stack arithmetic, stack manipulation and I/O / Python WASI']}
reject=('+. |','stack underflow')
def register(reg):
    reg('truera11','python',['-B','/tools/spire48611c/main.py'],[
      ('67*.|','42'),('3:2+..|','53'),('[skip]9`."ok".|','-9ok')],'esolangs.org/w/index.php?title=True_(Ractangle)&oldid=169256')
