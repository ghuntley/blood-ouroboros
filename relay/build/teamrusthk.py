from json import dumps
def scrap(s):
 assert s.endswith('\n')
 assert "$"+"{" not in s
 s=s[:-1]
 return 'print('+dumps(s,ensure_ascii=False)+');\n'
wrap={'scrap':scrap}
labels={'scrap':['Scrap','G4M37Z/SCRAP-LANG']}
def register(reg):
 reg('scrap',"teamrusthk",[],[('print("x${6 * 7}");', 'x42\n'), ('print("Hi");', 'Hi\n'), ('print("a\\nb");', 'a\nb\n')],'github.com/G4M37Z/SCRAP-LANG')
