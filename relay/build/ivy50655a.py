def emit(s):
 assert '"' not in s and '\n' not in s
 return '*main{start?"'+s+'"!}' 
wrap={'squishy2k':emit}
labels={'squishy2k':['Squishy2K','State transitions, string replacement and recursive functions / CPython WASI']}
negative='*main{finish?"x"!missing}'
def register(reg):
 reg('squishy2k','python',['-B','/tools/ivy50655a/main.py'],[('*main{start?"abc"!next}*next{"b"?"1"!}', 'a1c'), ('*main{start?flip("Hello-World")!}*flip{few "-" many?2 1!}', 'WorldHello'), ('*main{"x"?"y"! !other}*other{finish?"end"!}', 'end')],'github.com/catseye/Squishy2K/blob/master/src/squishy2k.pl')
