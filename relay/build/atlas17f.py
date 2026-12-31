import json
def unit(body):
    return 'import basics\n\nfunc main {\n'+body+'\n}\n'
def adept(s):
    assert s.isascii() and all(ord(c)>=32 or c in '\t\r\n' for c in s)
    return unit('    text String = '+json.dumps(s)+'\n    place(text)')
labels={'adept':['Adept','Adept 2.7 / CPython WASI']}
wrap={'adept':adept}
def register(reg):
    reg('adept','python',['-B','/tools/atlas17f/main.py'],[
        (unit('name String = "Alan"\nage int = 36\nheight uint = 189\nprint("Name is " + name)\nprint("Age is " + age)\nprint("Height is " + height + " cm")'),'Name is Alan\nAge is 36\nHeight is 189 cm\n'),
        (unit('age int = 17\nunless age > 21 {\nprint("young")\n}\nuntil age >= 21 {\nplace(age)\nage += 1\n}\nprint(age)'),'young\n1718192021\n'),
        (unit('n int = 6\nprint(n * 7)\nwhile n < 8 {\nn++\n}\nprint(n)'),'42\n8\n'),
        (adept('a"b\n{}\\'),'a"b\n{}\\')
    ],'github.com/AdeptLanguage/Adept/tree/ac2d766ae9929fb1ef9d25d36f775595b5f6a386')
