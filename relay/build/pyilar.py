def leaf(s):
 assert s.endswith('\n') and "'" not in s and "|" not in s
 return "show['"+s[:-1].replace('\\','\\\\').replace('\n','\\n')+"']\n"
def usl_hex(s):
 assert s.endswith('\n')
 return 'print("'+s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27').replace('|',r'\x7c')+'");\n'
wrap={'leaf':leaf}
labels={'leaf':['Leaf','nchauhan890/leaf-language']}
def register(reg):
 reg('leaf','python',['-B','/tools/pyilar/run.py'],[('show[6 * 7]\n','42\n'),(leaf('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/nchauhan890/leaf-language')
