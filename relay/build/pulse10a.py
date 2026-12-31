def encode(s):
    assert ']' not in s
    return '~{@t ['+s+']}~{|@t}\n'
wrap={'asig':encode}
labels={'asig':['Asig','Independent Asig variable and conditional evaluator / CPython WASI']}
negative='~{%test} ~{&:%test#?2}'
def register(reg):
    reg('asig','python',['-B','/tools/pulse10a/main.py'],[
        ('~{%Joe} ~{&:%Joe#+2} ~{|%Joe}','2'),
        ('~{@greeting [Hello, World!]} ~{|@greeting}','Hello, World!'),
        (r'~{%a}~{&:%a#+6}~{&:%a#*7}~{^:%a>41 \ ~{|%a}}~{^:%a<41 \ ~{|%a}}','42'),
        (encode('abc\n{}'),'abc\n{}')
    ],'esolangs.org/w/index.php?title=Asig&oldid=96252')
