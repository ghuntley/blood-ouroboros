def sampi(s):
 assert '"' not in s and s.endswith('\n')
 return 'set text to "'+s[:-1]+'" say(text)\n'
wrap={'sampi':sampi}
labels={'sampi':['Sampi','legospider15/Sampi']}
def register(reg):
 reg('sampi','lua',['/tools/teamluaag/sampi.lua'],[('set n to 0 repeat 6 as i: set n to n + i end say(n * 2)','42\n'),('set x to 1 until x > 4: set x to x * 2 end if x = 8: say("ok") else: say("bad") end','ok\n'),('say(2 + 3 * 4)','20\n'),(sampi('abc\n'),'abc\n')],'github.com/legospider15/Sampi')
