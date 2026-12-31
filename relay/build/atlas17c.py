def functionsftw(s):
    assert '\n' not in s
    pieces=s.split('"')
    return '''print("'''+'''");print('"');print("'''.join(pieces)+'''");'''
labels={'functionsftw':['FunctionsFTW','NutronStar45 / CPython WASI']}
wrap={'functionsftw':functionsftw}
def register(reg):
    reg('functionsftw','python',['-B','/tools/atlas17c/main.py'],[
        ('print(numToStr(mult(6,7)));','42'),
        ('setStr("a","foo");print(concatStr(getStr("a"),"bar"));','foobar'),
        ('setNum("i",0);label("l1");if(gt(10,i),(){print(numToStr(getNum("i")));setNum("i",add(getNum("i"),1));goto("l1");},(){});','0123456789'),
        (functionsftw('hi "there"'),'hi "there"')
    ],'esolangs.org/w/index.php?title=FunctionsFTW&oldid=139712')
