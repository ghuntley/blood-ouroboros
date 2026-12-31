def lanlang(s):
 assert s.endswith('\n') and '"' not in s
 return 'say("'+s[:-1]+'")\n'
wrap={'lanlang':lanlang}
labels={'lanlang':['LanLang','rybert79/lanlang']}
def register(reg):
 reg('lanlang','python',['-B','/tools/pyila/a.py'],[('let n = 6\nsay(n * 7)','42\n'),(lanlang('seven\n'),'seven\n')],'github.com/rybert79/lanlang')
def mooncake(s):
 from teamluaa import luacode
 return "print('"+luacode(s)[7:-3].replace(chr(92)+chr(34),r"\034").replace(chr(39),r"\039")+"')\n"
