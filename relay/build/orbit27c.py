def encode(s):
    return "console write: '"+s.replace(chr(92),chr(92)*2).replace("'", chr(92)+"'")+"'.\n"
wrap={'closuretalk':encode}
labels={'closuretalk':['Closuretalk','rdococ/tinytalk, Closuretalk compiler / Lua WASI']}
controls=[
 ("console print: (6 * 7).",'42\n'),
 ("x := 10. c := [inc x <- x + 1 | value x]. c inc. console print: c value.",'11\n'),
 ("base := [answer 42]. obj := [...base | text 'ok']. console write: obj text. console print: obj answer.",'ok42\n'),
 (encode("abc'\\X\n"),"abc'\\X\n")]
def register(reg):
 reg('closuretalk','lua',['/tools/orbit27c/main.lua'],controls,'github.com/rdococ/tinytalk/tree/5e7b54ce8449fd6b031d1906439937b3d2fe1020')
