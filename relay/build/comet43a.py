import json
def job(body):return 'static void Relay(Args _args)\n{\n'+body+'\n}\n'
def x(s):
 assert s.endswith('\n') and s.isascii()
 return job('str message = '+json.dumps(s[:-1])+';\ninfo(message);')
wrap={'xplus43':x}
labels={'xplus43':['X++','Local Dynamics X++ job and infolog subset / CPython WASI']}
controls=[(job('str 3 s="ABCDE"; info(s);'),'ABC\n'),(job('int n=2+3*4; info(strFmt("%1 %2",n,n-1));'),'14 13\n'),(job('str a="hi"; a=a+"!"; info(A);'),'hi!\n'),(x('a"b\\c\ndef\n'),'a"b\\c\ndef\n')]
def register(reg):reg('xplus43','python',['-B','/tools/comet43a/x.py'],controls,'learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/dev-ref/xpp-data-primitive')
