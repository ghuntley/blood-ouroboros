from json import dumps
def fipe(s):
 return dumps(s,ensure_ascii=False).replace(chr(39),chr(92)+'x27')+'\n'
wrap={'fipe':fipe}
labels={'fipe':['Fipe','fipe']}
def register(reg):
 reg('fipe','teamrustcj',[],[('[1, 2, 3] | map (n => n * 2) | fold 0 (a b => a + b)','12'),('"Hi"','Hi')],'github.com/ds1sqe/fipe')
