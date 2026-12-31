import json
def encode(s):
    return "var text = "+json.dumps(s,ensure_ascii=False)+"\nprint(text, filename='CON', end='')\n"
wrap={'laktano':encode}
labels={'laktano':['Laktano','Laktano var, persistent int, array and console subset / CPython WASI']}
controls={'laktano':[
('var n = [5,8,13]\nn = int\nprint(n + 4)','7\n'),
('var s = "not a number"\ns = int\nprint(s, end="!")','0!'),
("` concatenate\nvar x = 'q'\nx = x + 'u'\nprint(x, filename='CON')",'qu\n'),
(encode('a\r\n"\\\t\'!'),'a\r\n"\\\t\'!')]}
def register(reg):
    reg('laktano','python',['-B','/tools/atlas49b.py','laktano'],controls['laktano'],'esolangs.org/wiki/Laktano')
