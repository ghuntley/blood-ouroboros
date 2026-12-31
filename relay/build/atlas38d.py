def encode(s):
 assert s.isascii() and '\0' not in s
 return 'write("'+s.translate({34:'\\"',92:'\\\\',10:'\\n',13:'\\r',9:'\\t',8:'\\b',12:'\\f'})+'")\n'
wrap={'quake':encode}
labels={'quake':['Quake','CM3 Quake array and table interpreter / CPython WASI']}
def register(reg):
 reg('quake','python',['-B','/tools/atlas38d/quake.py'],[
 ('colors = ["red", ["green", "blue"]] colors += "white" write(colors[2] & ":" & colors[3])','blue:white'),
 ('tab = {"L":"left","R":"right"} write(tab{"L"}, tab{"missing"}, tab{"R"})','leftright'),
 ('% first\nx = ["a","b"] write("set:" & x, /* comment */ default-name)','set:a bdefault-name'),
 ('a = {"w":"wide"} write(a contains "w", a contains "x")','TRUE'),
 ('t = {"a":"apple","b":"bee"} write(t{"b"} & "-" & t{"a"})','bee-apple'),
 (encode('a"\\\n\\n\t%'),'a"\\\n\\n\t%')],
 'modula3.elegosoft.com/cm3/doc/help/cm3/quake.html')
