from json import dumps
def jexi(s):
 assert s.endswith('\n')
 return dumps({'$log':[{'$quote':s[:-1]}]},ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'jexi':jexi}
labels={'jexi':['Jexi','jexi 0.1.2 / QuickJS']}
def register(reg):
 reg('jexi','qjs',['--std','--script','/tools/teamjsilje-jexi.js'],[('{"$log":[{"$*":[6,7]}]}','42\n'),('{"$log":[{"$at":[[7,8],1]}]}','8\n')],'github.com/darrencruse/jexi/tree/709dd40f9f45f1bf7230f1a5483e513146d86a8e')
