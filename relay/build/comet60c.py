import json
def encode(s):
    assert s.endswith('\n')
    return '::print('+json.dumps(s[:-1])+')\n'
wrap={'indefinite':encode}
labels={'indefinite':['Indefinite','Arrow function and expression subset / CPython WASI']}
controls=[
    ('fn @add(a,b) => a+b;\n@x = 2;\n::print(add(x,5)*6)','42\n'),
    ('$v = "abc";\n::print(#v .. ":" .. v*2)','3:abcabc\n'),
    ('fn $times(a) => a*2; ::print(times(times(3))+4!)','36\n'),
    ('::print(1+3*4)\n::print','13\n\n'),
    (encode('a"b\\c\n'),'a"b\\c\n')]
negative='fn @bad(a) => a+;'
def register(reg):
    reg('indefinite','python',['-B','/tools/comet60c/indefinite.py'],controls,'esolangs.org/wiki/Indefinite')
