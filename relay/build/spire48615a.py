def prayer(body):
    return 'O Machine, hear me!\n'+body+'\nHail the Omnissiah!\n'
def emit(s):
    assert s.endswith('\n') and '\r' not in s and 'tome' not in s.split('\n')
    return prayer('\n'.join('Invoke Proclamation '+line for line in s[:-1].split('\n')))
labels={'mechanicum':['Mechanicum','Prayer interpreter / CPython WASI']}
wrap={'mechanicum':emit}
checks=[
(prayer('Salvage Datum x = 35\nInvoke RiteOfAddition x 7\nInvoke Proclamation tome'),'42\n'),
(prayer('Salvage Datum n = 3\nInvoke Proclamation n\nInvoke RiteOfSubtraction n 1\nSalvage Datum n = tome\nInvoke RiteOfBranch n 2'),'3\n2\n1\n'),
(prayer('Invoke RiteOfJump 3\nInvoke Proclamation no\nInvoke Proclamation yes'),'yes\n'),
(emit('a\n\nb\n'),'a\n\nb\n')]
def register(reg):
    reg('mechanicum','python',['-B','/tools/spire48615a/mechanicum.py'],checks,'esolangs.org/w/index.php?title=Mechanicum&oldid=156843')
