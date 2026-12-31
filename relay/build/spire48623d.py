import json
def encode(s):
 return 'drop 1 ("!" ++ '+json.dumps(s)+')\n'
wrap={'amanda':encode}
labels={'amanda':['Amanda','Amanda character lists and integer evaluator / CPython WASI']}
controls=[('sort (drop 2 "zzbad")','abd'),('itoa (# "az" + 3)','5'),("rep 'w' 3 ++ rjustify 4 \"ok\"","www  ok"),(encode('a"b\n'),'a"b\n')]
def register(reg):reg('amanda','python',['-B','/tools/spire48623d.py'],controls,'github.com/remco138/amanda')
