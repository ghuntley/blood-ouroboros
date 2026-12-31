import json
def phlang(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'phlang':phlang}
labels={'phlang':['pHLang','HENRYMARTIN5/PhLang']}
def register(reg):
 reg('phlang','python',['-B','/tools/pymmp44/run.py'],[('var x = 6\nprint(x * 7)\n','42\n'),('print(str_replace("xxy","x","a"))\n','aay\n'),(phlang('a"b\\n\n'),'a"b\\n\n')],'github.com/HENRYMARTIN5/PhLang')
