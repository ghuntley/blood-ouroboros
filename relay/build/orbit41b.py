def encode(s):
    assert s.endswith('\n') and s[:-1] and '=' not in s and not any(c.isspace() for c in s[:-1])
    return 'FIZZLANG\n1->1\n1='+s
labels={'fizzlang':['FizzLang','Local divisibility-rule DSL / CPython WASI']}
wrap={'fizzlang':encode}
def register(reg):
 reg('fizzlang','python',['-B','/tools/orbit41b/run.py'],[
 ('FIZZLANG\n1->6\n2=T\n3=U','1\nT\nU\nT\n5\nTU\n'),
 ('FIZZLANG\n14->16\n3=Fizz\n5=Buzz','14\nFizzBuzz\n16\n'),
 ('FIZZLANG\n8->9\n4=X\n2=Y\n3=Z','XY\nZ\n')],
 'esolangs.org/w/index.php?title=FizzLang&oldid=160445')
