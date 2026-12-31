def badlang2(s):
 assert s.endswith('\n') and '^' not in s and '#' not in s
 x=s[:-1].replace('\\','^').replace('"','#').replace('\n','\\n')
 return 'io#println(string#replace(string#replace("'+x+'", "^", "\\\\"), "#", """))\n'
wrap={'badlang2':badlang2}
labels={'badlang2':['Bad Lang 2','0x7d8/bad-lang-2']}
def register(reg):
 reg('badlang2',"teamrusteq",[],[('io#println(6*7)', '42\n'), ('io#println("Hi")', 'Hi\n'), ('io#println("a\\nb")', 'a\nb\n')],'github.com/0x7d8/bad-lang-2')
