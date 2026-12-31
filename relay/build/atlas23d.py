def encode(s):
    import json
    assert all(ord(c)>=32 or c in '\n\t' for c in s)
    return 'func main\n'+json.dumps(s,ensure_ascii=False)+' write\nend\n'
wrap={'funnylang':encode}
labels={'funnylang':['FunnyLang','FunnyLang postfix function subset / CPython WASI']}
controls=[
 ('func mul7 7 * end\nfunc main 6 mul7 . end','42.0'),
 ('func main var val 9 "val" @ val 4 > if "big" write else "small" write end end','big'),
 ('func main 3 while "ok" write 1 - end end','okokok'),
 ('func main 8 5 - dup * . end','9.0'),
 (encode('test "value"\n\\\t'),'test "value"\n\\\t')]
def register(reg):
    reg('funnylang','python',['-B','/tools/atlas23d/funny.py'],controls,'github.com/AlmostGalactic/FunnyLang/tree/d742216aedcc6464cf4f26c0d4704848aa70ee82')
