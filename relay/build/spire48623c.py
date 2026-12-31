import json
def encode(s):
 if not s.endswith('\n'):raise ValueError('requires a final newline')
 return json.dumps([{'message':s[:-1]},['print $message']],ensure_ascii=False)+'\n'
wrap={'executablejson':encode}
labels={'executablejson':['Executable JSON','Todd Davies Executable JSON methods, bindings and arithmetic / CPython WASI']}
controls=[('[{"x":7},{"y":6},["mul $z $x $y"],"print $z"]','42\n'),('[{"x":"red"},{"say":{"params":["value"],"body":[["print colour $value"]]}},"!say $x"]','colour red\n'),('[{"x":5},{"y":2},"sub $a $x $y","add $a $a $x","print $a"]','8\n'),(encode('X\\n\n$y\n'),'X\\n\n$y\n')]
def register(reg):reg('executablejson','python',['-B','/tools/spire48623c.py'],controls,'gist.github.com/Todd-Davies/7666505')
