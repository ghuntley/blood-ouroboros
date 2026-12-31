import json
def format_literal(s):
    return json.dumps(s.replace('%','%%'),ensure_ascii=False)
def bluespec(s):
    assert s.endswith('\n')
    return 'module mkRelay(Empty);\nrule send;\n$display('+format_literal(s[:-1])+');\n$finish(0);\nendrule\nendmodule\n'
def pixilang(s):
    fmt=s.replace('%','%%')
    data=fmt.encode()
    if b'$' not in data:return 'printf('+json.dumps(fmt,ensure_ascii=False)+')\nhalt\n'
    def index(i):
        if b'__INSERT_TABLE__' in data[:i]:return f'strlen(msg) - {len(data)-i}'
        return i
    changes=''.join(f'msg[{index(i)}] = 36\n' for i,c in enumerate(data) if c==36)
    return 'msg = '+json.dumps(fmt.replace('$','!'),ensure_ascii=False)+'\n'+changes+'printf(msg)\nhalt\n'
wrap={'bluespec':bluespec,'pixilang':pixilang}
labels={'bluespec':['Bluespec','Local BSV guarded-rule simulation subset / CPython WASI'],'pixilang':['Pixilang','Local Pixilang byte container subset / CPython WASI']}
def register(reg):
    reg('bluespec','python',['-B','/tools/orbit52a/bluespec.py'],[
('''module mkCount(Empty);
Reg#(int) x <- mkReg(2);
rule count (x < 5);
x <= x + 1;
$display("%0d", x);
endrule
rule done (x >= 5);
$finish(0);
endrule
endmodule''','2\n3\n4\n'),
('''module mkSwap(Empty);
Reg#(int) a <- mkReg(4);
Reg#(int) b <- mkReg(6);
rule swap (a < b);
a <= b;
b <= a;
endrule
rule done (a >= b);
$display("%0d:%0d", a, b);
$finish(0);
endrule
endmodule''','6:4\n'),(bluespec('test 50%\n'),'test 50%\n')],'csg.csail.mit.edu/6.375/6_375_2019_www/resources/bsv_by_example.pdf')
    reg('pixilang','python',['-B','/tools/orbit52a/pixilang.py'],[
('buf = new(4)\nclean(buf, 7)\nbuf[1] = buf[0] * 6\nprintf("%d:%d", get_size(buf), buf[1])\nhalt','4:42'),
('s = "abcde"\nprintf("%d", strlen(s) + 3)\nhalt','8'),
(pixilang('test 50%\n'),'test 50%\n')],'warmplace.ru/soft/pixilang/Pixilang%20User%20Manual.pdf')
