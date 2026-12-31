from json import dumps
def codyscript(s):
 t=s.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'").replace(chr(10),chr(92)+'n')
 return dumps({'x':"'"+t+"'"},ensure_ascii=False)+'\n'
wrap={'codyscript':codyscript}
labels={'codyscript':['CodyScript','codyscript-core']}
def register(reg):
 reg('codyscript','teamrustcv',[],[('{"x":"6 * 7"}','42'),('{"do":[{"ret":{"val":"Hi"}}]}','Hi'),('{"do":[{"set":{"n":6}},{"ret":{"x":"n*7"}}]}','42')],'github.com/cody-script/core')
