def night(s):
 assert s.endswith('\n') and '"' not in s and s.isascii()
 return '"'+s[:-1]+'" print\n'
wrap={'night_nt':night}
labels={'night_nt':['Night','ZippyMagician/Night']}
def register(reg):
 reg('night_nt','teamrustnk',[],[('6 7 * print','42\n'),('"abc" print','abc\n'),('10 3 - print','7\n'),('2 2 + 3 * print','12\n')],'github.com/ZippyMagician/Night')
def kimchi(s):
 from json import dumps
 assert s.endswith('\n')
 text=dumps(s[:-1],ensure_ascii=True)[1:-1].replace('\\"',r'\u0022').replace('`',r'\u0060').replace('$',r'\u0024')
 return "print `"+text+"`\n"
