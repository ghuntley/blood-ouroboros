def selectional(s):
 assert s.startswith('"') and s.endswith('" -> Print\n') and s.count('"')==2
 # Read prefix length and delete it. Build U+0022 from ! and paste
 # twice, at offset 0 and ten code points before the end.
 code="2]$],'![1{(]1}?0[0];0[9]2}-[(];0[0]#"
 return str(len(code)+2)+code+s.replace('"','')
wrap={'selectional':selectional}
labels={'selectional':['Selectional','dnek/selectional']}
def register(reg):
 reg('selectional','python',['-B','/tools/teamesor/main.py'],[('4],#Hello, World!\n','Hello, World!\n'),("'a['{]?~;0]","abcdefghijklmnopqrstuvwxyz"),(selectional('"abc" -> Print\n'),'"abc" -> Print\n')],'github.com/dnek/selectional/tree/d96025439191d17c118870b8ed67b34f7ceac29e')
