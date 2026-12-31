import json
def app(body):
 return 'import subscript.language\nimport subscript.Predef._\nobject Main {\n  def main(args: Array[String]): Unit = runScript(live)\n  '+body+'\n}\n'
def emit(x):return '{!print('+json.dumps(x)+')!}'
def mapping(x,a,b):
 return '{!print('+json.dumps(x)+'.map(c => '+json.dumps(a)+' + c.toInt + '+json.dumps(b)+').mkString)!}'
def subscript(t):
 if hasattr(t,'orig'):
  return app('script live = '+emit(t.head)+' '+mapping(t.orig,'⁄','⁄⎙')+' '+emit('⏱')).replace('\nobject','; object').replace('\nimport','; import').replace('\n  script','; script').replace('\n',' ')
 return app('script live = '+emit(t))
wrap={'sub56052':subscript}
labels={'sub56052':['subscript','SubScript sequential composition and Scala atomic blocks / CPython WASI']}
controls=[(app('script live = {!println("Hello")!} {!println("World")!}'),'Hello\nWorld\n'),(app('script live = a b a\n  script a = {!print(6 * 7)!}\n  script b = {!print(" ")!}'),'42 42'),(app('script live = '+mapping('Ab','[',']')),'[65][98]'),(app('script live = {!println(3 + 5)!}'),'8\n')]
negative=app('script live = missing')
def register(reg):reg('sub56052','python',['-B','/tools/sun56052e/run.py'],controls,'github.com/scala-subscript/subscript')
