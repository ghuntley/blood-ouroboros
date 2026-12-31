from json import dumps
def jsonscript(s):
 return dumps({'$quote':s},ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'jsonscript':jsonscript}
labels={'jsonscript':['JSONScript','jsonscript-js 0.6.0 / QuickJS']}
def register(reg):
 reg('jsonscript','qjs',['--std','--script','/tools/teamjsiljl-jsonscript.js'],[('{"$if":{"$>":[7,6]},"$then":{"$*":[6,7]},"$else":0}','42'),('{"$exec":"str","$method":"concat","$args":["hey","!"]}','hey!')],'github.com/JSONScript/jsonscript-js/tree/4b17d7f263b8db928d2e8fe3e3d828550d07cafc')
