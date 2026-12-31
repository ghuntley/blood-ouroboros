def weather(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
def plum(s):
 assert s.endswith('\n')
 t=s[:-1].translate({ord(c):'\\u%04x'%ord(c) for c in '"\\\n\r\t'+"'"} )
 return "result = '"+t+"';\n"
wrap={'weather':weather}
labels={'weather':['Weather','zanderlewis/weather']}
def register(reg):
 reg('weather','teamrustmt',[],[('print(6*7)', '42\n'),('print("Hi")','Hi\n'),('x = 7\nprint(x*6)','42\n')],'github.com/zanderlewis/weather')
