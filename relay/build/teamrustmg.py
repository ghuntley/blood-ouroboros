def kscmatrix(s):
 assert s.endswith("\n") and '"""' not in s and not s[:-1].endswith(chr(34))
 return 'print("""'+s[:-1]+'""");\n'
wrap={'kscmatrix':kscmatrix}
labels={'kscmatrix':['K (K-S-C)','K-S-C/K']}
def register(reg):
 reg('kscmatrix',"teamrustmg",[],[('print([[6]] @ [[7]]);', '[[42.0]]\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/K-S-C/K')
