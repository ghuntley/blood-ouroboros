def mojilang(s):
 assert s.endswith('\n') and '"' not in s
 return '🗣️("'+s[:-1]+'");\n'
def merilang(s):
 assert s.endswith('\n') and s.count('"')==2
 text=s[:-1].replace('\\','\\\\').replace("'","\\'").replace('\n','\\n')
 return "likho('"+text.replace('"',r"'+shabd(['\''])[1]+'")+"')\n"
wrap={'mojilang':mojilang}
labels={'mojilang':['Mojilang','abadhikari/Mojilang']}
def register(reg):
 reg('mojilang','python',['-B','/tools/pymmp38/run.py'],[('🥸 x ✍️ 10 ➕ 20;\n🗣️(x);\n','30\n'),('🗣️(6 ✖ 7);\n','42\n'),(mojilang("hello'foo\n"),"hello'foo\n")],'github.com/abadhikari/Mojilang')

def nurture(s):
 from pymmp34 import nurture as emit
 assert '~S~' not in s
 return emit(s.replace(chr(92),'~S~'))[:-2]+".replace('~S~','\\\\'))\n"
