import re
start='I want to tell you a secret'
end='I just want to say, you are fooled.\n'
def link(cmd,n):return cmd+', please read line '+str(n)+'.\n'
def spam(s):
    cmds=[start]
    for t in re.split(r'(["\n])',s):
        if t:cmds.append('Speak '+str(ord(t)) if t in ('"','\n') else 'Print "'+t+'"')
    return ''.join(link(line,i) for i,line in enumerate(cmds,2))+end
wrap={'spam':spam}
labels={'spam':['Spam','None1 / independent Python interpreter']}
negative={'spam':link('Say 1',2)+end}
def register(reg):
    reg('spam','python',['-B','/tools/nova07a/main.py'],[
        (link('Set a to 4','a')+link(start,1)+end+link('Multiply a by 11',5)+link('Subtract a by 2',6)+link('Say a',9),'42'),
        (link(start,2)+link('Add x by 65601',3)+link('Speak x',0)+end,'A'),
        (spam('Hello, World!\n"b"'),'Hello, World!\n"b"')
    ],'esolangs.org/w/index.php?title=Spam&oldid=174188')
