import json
def enc(s):return json.dumps(s)+' print\n'
wrap={'mncat19':enc}
labels={'mncat19':['Mn','mn quotations, bindings, stack and conditional execution / CPython WASI']}
controls=[('1 (dup 4 <=) (print 1 +) while','1234'),('4 (a) let 7 (a) bind a 6 * puts','42\n'),('6 (dup 3 mod 0 ==) ("Fizz" print pop) when','Fizz'),(enc('test\n'),'test\n')]
reject='(1 2 +'
def register(reg):reg('mncat19','python',['-B','/tools/spr52019b/main.py'],controls,'rosettacode.org/wiki/FizzBuzz?oldid=423503#mn')
