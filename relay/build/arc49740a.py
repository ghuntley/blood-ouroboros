from json import dumps
def line(s):
    assert s.endswith('\n')
    return dumps(s[:-1],ensure_ascii=False)
def misty(s):
    return 'misty program hello_world() {\n    log console: '+line(s)+'\n}\n'
def telephone(s):
    assert '|' not in s and s.endswith('\n')
    return '_p'+s[:-1]+'|\n'
def wortel(s):
    assert '{@' not in s
    return '!console.log '+line(s)+'\n'
wrap=dict(honu49740=lambda s:'printf("~a", '+dumps(s,ensure_ascii=False).replace("|",r"\u007c").replace("{",r"\u007b")+')\n', misty49740=misty,wortel49740=wortel,arrr49740=lambda s:'say '+line(s)+'\n',rom49740=lambda s:'Scrie '+line(s)+'\n',telephone49740=telephone)
links=['github.com/racket/honu/blob/d6d6c5f672e334232d1593927f9f0463ad5fc472/honu/scribblings/honu.scrbl','mistysystem.com/doc/programs.html','github.com/atennapel/Wortel/tree/ef862abf23b4a8b54b29437ee6db3b2d26936cf2/examples']+['esolangs.org/w/index.php?title='+x for x in ['Arrr-bay&oldid=202606','%21Romanian&oldid=151751','Telephone&oldid=181688']]
labels={k:[n,'Independent subset of '+n] for k,n in zip(wrap,['honu','Misty','Wortel','Arrr-bay','!Romanian','Telephone'])}
tests={
'honu49740':[('var n = 7; printf("~a\\n", n * 6)','42\n'),('printf("x ~a y ~a", 3, 5)','x 3 y 5'),('printf("~a", (8 - 2) * 3)','18')],
'misty49740':[(misty('hey\n'),'hey\n'),('def n: 7\nlog console: n * 6','42\n'),('var a: "Hi"\nassign a: a && "you"\nlog console: a','Hi you\n')],
'wortel49740':[('!console.log + 2 * 4 10','42\n'),('@var n 8\n!console.log - n 1','7\n'),('!console.log + "hi" "!"','hi!\n')],
'arrr49740':[('times 2 (say "go")','go\ngo\n'),('if eq 1 2 say "no" say cat "a" "b" "c"','abc\n'),('say add 40 2','42\n')],
'rom49740':[('n = 7\nScrie n * 6','42\n'),('Pentru i <- 1,3,1\n    Scrie i','1\n2\n3\n'),('Scrie "Salut"','Salut\n')],
'telephone49740':[('vk6vk*7p|k','42\n'),('aabc|tpt|','abc\n'),('vx9vx-3p|x_pDone|','6\nDone\n')]}
bad=dict(zip(wrap,['printf("~a")','def a: 2\nassign a: 3','!console.log + 1','times 33 sit','Scrie z','_poops']))
def register(reg):
    for k,url in zip(wrap,links):reg(k,'python',['-B','/tools/arc49740a/main.py',k],tests[k],url)
