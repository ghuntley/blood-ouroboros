def kozmo(s):
 q = """degisken t = metin(["'"]) degisken q = t[1] """
 return q+'dosya_yaz("/dev/stdout", "'+s.replace('"','" + q + "')+'")\n'
wrap={'kozmolang':kozmo}
labels={'kozmolang':['KozmoLang','kozmo-space/kozmo-lang']}
def register(reg):
 reg('kozmolang','python',['-B','/tools/pyilj/run.py'],[('degisken x = 6 yazdir(x * 7)','[KOZMO] 42\n'),(kozmo('a"b\nc\n'),'a"b\nc\n' )],'github.com/kozmo-space/kozmo-lang')
