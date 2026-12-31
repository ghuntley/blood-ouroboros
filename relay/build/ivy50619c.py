import json
def enc(s):return 'print('+json.dumps(s)+');\n'
wrap={'salmon19':enc}
labels={'salmon19':['Salmon','Salmon range iteration and conditional console statements / CPython WASI']}
controls=[('iterate (i; [1...4]) if (i % 2 == 0) "even"! else i!','1\neven\n3\neven\n'),('iterate (x; [1...3]) print(x*x);','149'),('standard_output.print("hi"); 7!','hi7\n'),(enc('x\n'),'x\n')]
reject='print("abc")'
def register(reg):reg('salmon19','python',['-B','/tools/ivy50619c/main.py'],controls,'rosettacode.org/wiki/FizzBuzz?oldid=423503#Salmon')
