import json
def kuin(s):
    return 'func main()\n    var s: []char :: '+json.dumps(s,ensure_ascii=False)+'\n    do cui@print(s)\nend func\n'
wrap={'kuin':kuin}
labels={'kuin':['Kuin','Original typed console subset / CPython WASI']}
negative={'kuin':('func main()\nvar n: int :: "hi"\nend func','wrong type')}
def register(reg):
    reg('kuin','python',['-B','/tools/comet08d/main.py'],[
       ('func main()\ndo cui@print("Kuin" ~ " Test " ~ "Program\\n")\nend func','Kuin Test Program\n'),
       ('func main()\nvar a: int :: 6 * 7\ndo cui@print(a.toStr() ~ ", " ~ (23 % 7).toStr())\nend func','42, 2'),
       ('func main()\nvar s: []char :: ""\nfor i(1, 3)\ndo s :~ i.toStr()\nend for\ndo cui@print(s)\nend func','123'),
       (kuin('say "hi"\n\\abc\n'),'say "hi"\n\\abc\n'),
    ],'github.com/kuina/Kuin/blob/7139b14916cf9974f78cf449419acee47fbeb695/build/test_data/test.kn')
