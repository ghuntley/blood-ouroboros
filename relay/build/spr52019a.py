import json
def enc(s):
 assert s.isascii()
 return '[WEN]['+json.dumps(s)+']\n'
wrap={'kengq19':enc}
labels={'kengq19':['坑Q9+','Accumulator, counted loops and string expressions / CPython WASI']}
controls=[('3{+}so','9'),('2{2{+}o}','24'),('[WEN][[JING]["ABC"]]','CBA'),('问["hi下"]','hi\n')]
reject='[WEN][a'
def register(reg):reg('kengq19','python',['-B','/tools/spr52019a/main.py'],controls,'esolangs.org/w/index.php?title=%E5%9D%91Q9%2B&oldid=153209')
