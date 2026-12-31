def tinyscript(s):
 assert "'" not in s
 return "'"+s+"'\n"
wrap={'tinyscript':tinyscript}
labels={'tinyscript':['TinyScript','tinyscript']}
def register(reg):
 reg('tinyscript','teamrustcl',[],[('6 * 7','42'),("'Hi'",'Hi')],'codeberg.org/dibbots/tinyscript')
