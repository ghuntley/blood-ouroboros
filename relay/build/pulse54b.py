import json
def encode(s):return 'print('+json.dumps(s,ensure_ascii=False)+');\n'
wrap={'yakl':encode}
labels={'yakl':['Yakl','Functions, lists and expressions subset / CPython WASI']}
t='abc\\"d\t\n'
controls=[('f=function(x){y=x+x;y+y;};print(f(8));','32'),('a=[1,2];print(extend(a,7)[2]+len(a));','10'),('print("hello"+" world");','hello world'),(encode(t),t)]
negative='print([1][4]);'
def register(reg):
 reg('yakl','python',['-B','/tools/pulse54b/yakl.py'],controls,'esolangs.org/w/index.php?title=Yakl&oldid=178450')
