import json
def section(lang,code):return '=== -Change to ['+lang+']- ===\n'+code+'\n=== END ===\n'
def enc(s):
 assert s.isascii() and '=== END ===' not in s
 return section('BFInfinity','+'*ord(s[0])+'.')+section('Python','print('+json.dumps(s[1:])+', end="")')
wrap={'pstfmix19':enc}
labels={'pstfmix19':['PSTF','PSTF embedded script dispatcher with separate Python and tape interpreters / CPython WASI']}
controls=[(section('BFInfinity','++++++++[>++++++++<-]>+.'),'A'),('execute("Python", "x = 7\\nprint(x * 6)")','42\n'),(section('Python','print("OK")')+section('Brainfuck','+'*33+'.'),'OK\n!'),(enc('Hi!\n'),'Hi!\n')]
reject=section('BFInfinity','[+')
def register(reg):reg('pstfmix19','python',['-B','/tools/ivy50619d/main.py'],controls,'esolangs.org/w/index.php?title=PSTF&oldid=155558')
