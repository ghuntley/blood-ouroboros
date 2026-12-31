def source(s):
    import re;assert ']' not in s and '\n' not in s and not re.search(r'{[A-Za-z]\w*}',s),re.findall(r'{.{0,25}',s)[:4]
    return 'Say ['+s+']\n'
wrap={'aivr':source}
labels={'aivr':['Aivr','Voice response text transcript, variables and branching / Python WASI']}
reject=('Say [{missing}]','undefined variable')
def register(reg):
    reg('aivr','python',['-B','/tools/pulse11c/main.py'],[
       ('Set a as 7\nSet b as 6\n*b to a\nSay [answer={a}]','answer=42'),
       ('Set n as 1\nIf n = 1 happens\nThen,\nSay [yes]\nGoto 8\nIf not,\nSay [no]\nOut','yes'),
       (source('Test'),'Test')],'esolangs.org/w/index.php?title=Aivr&oldid=157436')
