import json
def main(s):
    return 'MAIN\n<<\n'+s+'\n>>\n'
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return main(json.dumps(s[:-1])+' disp')
wrap={'rpl2':encode}
labels={'rpl2':['RPL/2','Reverse Polish Lisp/2 named program subset / CPython WASI']}
controls=[
(main('6 7 * ->str disp'),'42\n'),
(main('3 do dup ->str disp 1 - until dup 0 == end drop'),'3\n2\n1\n'),
(main('1 plural disp 3 plural disp')+'PLURAL\n<< dup ->str " cup" + swap if 1 <> then "s" + end >>','1 cup\n3 cups\n'),
(main('0 if dup then "up" else "down" end disp drop'),'down\n'),
(encode('a "quoted" line\nnext!\n'),'a "quoted" line\nnext!\n')]
bad=[main('disp'),main('1 if 1 then "incomplete" disp'),main('BADWORD')]
def register(reg):
    reg('rpl2','python',['-B','/tools/pulse17d/rpl2.py'],controls,'rosettacode.org/wiki/Category:RPL/2?oldid=416657')
