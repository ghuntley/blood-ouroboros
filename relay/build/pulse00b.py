import json
def emit(s):
 assert s.endswith('\n') and '#{' not in s
 return 'pokazl '+json.dumps(s[:-1],ensure_ascii=False)+'\n'
wrap={'alexscript':emit}
labels={'alexscript':['AlexScript','Polish scalar and collection statements / CPython WASI']}
bad=[b'niech = 9',b'pokazl unknown',b'jesli 1 {']
def register(reg):
 reg('alexscript','python',['-B','/tools/pulse00b/alex.py'],[
 ('niech n = 2 + 4 * 10\npokazl n','42\n'),
 ('niech suma = 0\ndla x w [1,2,3,4] { suma = suma+x }\npokazl suma','10\n'),
 ('niech x=3\ndopóki x>0 { pokażl x x=x-1 }','3\n2\n1\n'),
 ('niech wiek=15\njesli wiek >= 18 { pokazl "adult" } albojesli wiek >= 13 { pokazl "wiek #{wiek}" } albo { pokazl "kid" }','wiek 15\n'),
 (emit('a"b\\c\n'),'a"b\\c\n')],'github.com/N3BCKN/alexscript')
