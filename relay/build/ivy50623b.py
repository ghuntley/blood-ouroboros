import json
def encode(s):return 'message # out = '+json.dumps(s)+' .\n'
controls=[('var # out = "Hello world" .','Hello world'),('var # = 70 - 5 .','A'),('cnt # = 3 { msg . cnt - 1 }'.replace('cnt #','msg # out = "ok" cnt #'),'okokok'),('a # = 67 b # = a - 1 . a .','BC'),(encode('a"b\\c\n'),'a"b\\c\n')]
bad='foo # = 2 { foo .'
# registered
wrap={'bfasm8':encode}
labels={'bfasm8':['BF-ASM:8','BF-ASM:8 variable selection, declaration, copy, subtraction, output and loops subset / CPython WASI']}
def register(reg):reg('bfasm8',"python",["-B","/tools/ivy50623b.py"],controls,'esolangs.org/w/index.php?title=BF-ASM:8&oldid=76621')
