import json
def thirtythree(s):
 t=json.dumps(s,ensure_ascii=False)[1:-1].replace(r'\"',r'\x22')
 return '"'+t+'"p\n'
wrap={'thirtythree':thirtythree}
labels={'thirtythree':['33','TheOnlyMrCat/33, Rust port']}
def register(reg):
 reg('thirtythree','teamrustthirtythree',[],[
  ('6c7xoi','42\n'),
  ('4az1[om]i','4321\n'),
  ('''{"Hello"p}'Hello'{", "p}', '{"World"p}'World'{"!"pi}qqqq''','Hello, World!\n'),
  ('''Z"one"y"two"y1btpi''','two\n'),
  ('''9c'key'sctlo''','9'),
  (thirtythree('Hi "33" 世界\\!\n'),'Hi "33" 世界\\!\n')
 ],'github.com/TheOnlyMrCat/33')
