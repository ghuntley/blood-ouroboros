def encode(s):
 assert s.isascii() and s.endswith('\n')
 esc={n:'\\%02X'%n for n in [*range(32),34,36,92,127]}
 return ':put "'+s[:-1].translate(esc)+'";\n'
wrap={'routeros':encode}
labels={'routeros':['RouterOS Script','RouterOS local command and expression subset / CPython WASI']}
def register(reg):
 reg('routeros','python',['-B','/tools/atlas38a/ros.py'],[
 (':local word "house"; :put ([:pick $word 1 4] . "!" . [:len $word]);','ous!5\n'),
 (':local qty 9; :set qty ($qty * 4 + 6); :put "sum=$qty";','sum=42\n'),
 (':local s "nautilus"; :put [:pick $s 3]; :put [:find $s "til"];','t\n3\n'),
 (':put ("\\41" . "\\42" . "\\43");','ABC\n'),
 (encode('a"b $word \\42\nXYZ\n'),'a"b $word \\42\nXYZ\n')],
 'manual.mikrotik.com/docs/developer-guides/scripting/')
