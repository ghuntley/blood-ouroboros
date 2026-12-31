def plum(s):
 assert s.endswith('\n')
 t=s[:-1].translate({ord(c):'\\u%04x'%ord(c) for c in '"\\\n\r\t'})
 return 'result = "'+t+'";\n'
wrap={'plum':plum}
labels={'plum':['Plum','mbeepo/plum']}
def register(reg):
 reg('plum','teamrustmn',[],[('result = 6 * 7;', '42\n'),('result = "Hi";','Hi\n'),('nice = "abc"; result = nice * 2;', 'abcabc\n')],'github.com/mbeepo/plum')
