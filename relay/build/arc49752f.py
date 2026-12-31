import json
def skeleton(body):
 return 'module demo;\nbehavior T{\npublic T() {}\nString merge(String x, String y){ return x+y; }\nvoid act(String[] args) {\n'+body+'\n}\n}\n'
def salsa52(s):
 assert s.endswith('\n')
 return skeleton('standardOutput<-println('+json.dumps(s[:-1])+');')
wrap={'salsa52':salsa52}
labels={'salsa52':['Simple Actor Language System and Architecture','Original SALSA local message and continuation subset / CPython WASI']}
controls=[(skeleton('self<-merge("foo","bar")@\nstandardOutput<-println(token);'),'foobar\n'),(skeleton('self<-merge("a","b")@\nself<-merge(token,token)@\nstandardOutput<-println(token);'),'abab\n'),(skeleton('standardOutput<-println("test")@\nstandardOutput<-println("bye");'),'test\nbye\n'),(salsa52('hi\nthere\n'),'hi\nthere\n')]
negative=skeleton('standardOutput<-println(token);')
def register(reg):reg('salsa52','python',['-B','/tools/arc49752f/run.py'],controls,'pldb.io/concepts/salsa.html')
