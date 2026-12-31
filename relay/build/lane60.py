import re

def queueue(s):
    p = ['new "q"']
    for chunk in re.findall(rb'[ -!#-_a-~]+|.', s.encode(), re.S):
        if chunk.isascii() and chunk.decode().isprintable() and chunk not in (b'"',b"`"):
            val = '$"' + chunk.decode() + '"'
        else:
            val = str(chunk[0])
        p.append('queue ' + val + ' to "q"')
    return '\n'.join(p) + '\nqueue "q" to "main"\noutput from "main"\n'

wrap={'queueue':queueue}
labels={'queueue':['Queueue','Original FIFO subset / CPython WASI']}
tests=[
('new "q"\nqueue 21 to "q"\nqueue 42 to "q"\ntransfer from "q" to "garbage"\noutput from "q"\n','42'),
('new "a"\nqueue $"AB" to "a"\nqueue 67 to "a"\nqueue "a" to "main"\noutput from "main"\n','ABC'),
('new "a"\nqueue 1 to "main" ?"a"=="empty"\nqueue 7 to "a"\nqueue 2 to "main" ?"a"=="empty"\noutput from "main"\n','1')]
def register(reg):
    reg('queueue','python',['-B','/tools/lane60/queueue.py'],tests,'esolangs.org/w/index.php?title=Queueue&oldid=156890')
