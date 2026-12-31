def marathilang(s):
 assert s.endswith('\n')
 return ''.join("मुद्रण('"+line.replace("'", """' + "'" + '""")+"')\n" for line in s[:-1].split('\n'))
wrap={'marathilang':marathilang}
labels={'marathilang':['MarathiLang','Hardik-369/marathi-lang']}
def register(reg):
 reg('marathilang','python',['-B','/tools/pymmp16/mrun.py'],[('चल x = ६\nमुद्रण(x * ७)\n','42\n'),('मुद्रण("a" + "b")\n','ab\n'),(marathilang('a"b\'c\n'),'a"b\'c\n')],'github.com/Hardik-369/marathi-lang')
