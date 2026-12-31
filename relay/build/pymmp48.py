import json
def omilang(s):
 assert s.endswith('\n') and '~' not in s
 return 'println('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'omilang':omilang}
labels={'omilang':['Omi','OmiLang/Omi']}
def register(reg):
 reg('omilang','python',['-B','/tools/pymmp48/run.py'],[('println(6 * 7)\n','42\n'),('println("n=~(3+2)")\n','n=5\n'),(omilang('a"b\\n\n'),'a"b\\n\n')],'github.com/OmiLang/Omi')
