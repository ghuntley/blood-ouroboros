import json
def encode(s):
    return 'STR 0 '+json.dumps(s,ensure_ascii=False)+'\nOUT 0\n'
wrap={'quell':encode}
labels={'quell':['Quell','call queue and typed cell subset / CPython WASI']}
controls=[
('INT 0 1\nINT 1 2\nJMP a\nOUT 0\nJMP done\na:\nJMP b\nOUT 1\nJMP done\nb:\nRET\ndone:\n','1'),
('INT 1 7\nINT 2 6\nMUL 1 2\nOUT 1\n','42'),
('STR 0 "ok"\nINT 1 2\nADD 0 1\nOUT 0\n','ok2'),
('INT 0 3\nSET 1 1\nagain:\nOUT 0\nSUB 0 1\nJNZ 0 again\n','321'),
('INT 0 4\nJMP first\nOUT 0\nJMP done\nfirst:\nINT 1 3\nADD 0 1\nRET\ndone:\n','7')]
def register(reg):
    reg('quell','python',['-B','/tools/pulse56b/quell.py'],controls,'esolangs.org/w/index.php?title=Quell&oldid=121265')
