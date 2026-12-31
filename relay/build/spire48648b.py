import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return "message '"+s[:-1].replace("'","''")+"';\n"
wrap={'oroad48':emit}
labels={'oroad48':['OpenROAD','OpenROAD 4GL assignments, messages and expressions subset / QuickJS']}
def register(reg):
 reg('oroad48','qjs',['--std','--script','/tools/spire48648b.js'],controls,'docs.actian.com/openroad/6.0/LangRef/Message_Statement.htm')
controls=[('x := 9 * 5 - 3; message varchar(x);', '42\n'), ("s = 'Can''t'; message s + ' go';", "Can't go\n"), ("message lowercase('HELLO');", 'hello\n')]
negative='message missing;'
