def yascl(s):
 assert s.endswith('\n') and '"' not in s
 return 'write("'+s[:-1]+'")\n'
wrap={'yascl':yascl}
labels={'yascl':['YASCL','utshowmh/yascl']}
def register(reg):
 reg('yascl','teamrustuzyascl',[],[('let mul = |x, y| { x * y }\nwrite(mul(6,7))','42\n'),('let a = 3\nwrite(a+2)','5\n'),('write("Hi")','Hi\n')],'github.com/utshowmh/yascl')

# Insert one normal YASCL string program around the generated AEQUIL instructions.
import pyild
class Source(str):
 pass
def around_aequil(program):
 src=Source(yascl(program))
 src.original=program
 return src
def lichen(program):
 src=pyild.lichen_ae(program.original)
 prefix,tail=src.rsplit('\nprint(',1)
 assert tail.endswith(')\n')
 import json
 return prefix+'\nprint('+json.dumps('write("')+' + '+tail[:-2]+' + '+json.dumps('")')+')\n'
pyild.encoders['yascl']=pyild.emit
