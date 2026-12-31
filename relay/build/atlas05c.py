import json
prelude='use("pnuts.lib")\n'
def encode(s):
    assert s.isascii()
    return prelude+'print('+json.dumps(s)+')\n'
wrap={'pnuts':encode}
labels={'pnuts':['Pnuts','Pnuts array, iteration and pnuts.lib subset / CPython WASI']}
controls=[
 (prelude+'names = ["Zoe", "Ann", "Tom"]\nsort(names)\nfor (n : names) printf("Dear %s%n", n)\n','Dear Ann\nDear Tom\nDear Zoe\n'),
 (prelude+'s = 0\nfor (x : [9, 15, 18]) s = s+x\nprintln(s)\n','42\n'),
 (prelude+'x = 4\nfor (y : [3,5]) printf("%d%% ", x*y+1)\n','13% 21% '),
 (encode('a "\\$x \t\n'),'a "\\$x \t\n')]
def register(reg):
    reg('pnuts','python',['-B','/tools/atlas05c/pnuts.py'],controls,'pldb.io/concepts/pnuts.html')
