from json import dumps
def esharp(s):
    assert s.endswith('\n') and '\n' not in s[:-1]
    return 'display ' + dumps(s[:-1],ensure_ascii=False) + '\n'
def elangpl(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
    return 'say "' + s[:-1] + '"\n'
def easypython(s):
    assert s.endswith('\n')
    body=s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22').replace(' ',r'\x20')
    body=body.replace('.',r'\x2e')
    return "prnt '" + body + "'\n"

wrap={'esharp':esharp,'elangpl':elangpl,'easypython':easypython}
labels={'esharp':['E# (adarsh4422)','adarsh4422/E-Sharp'],'elangpl':['E-Lang','OneDevelopmentPL/E-Lang'],'easypython':['EasyPython','Maplerxyz/easypython']}
files={'esharp':'esharprun','elangpl':'elangrun','easypython':'easyrun'}
samples={
'esharp':[('create number x as 7\ndisplay x times 6','42\n'),('repeat 2 times\n display "abc"\nend repeat','abc\nabc\n')],
'elangpl':[('let x be 5\nadd 3 to x\nsay x\n','8\n'),('say "sun" plus "set"\n','sunset\n')],
'easypython':[('var x = 6\nprnt x*7\n','42\n'),('var fruit = red apple\nprnt fruit\n','red apple\n')]}
def register(reg):
    for id,(label, repo) in labels.items():
        reg(id,'python',['-B','/tools/pymineeh21/'+files[id]+'.py'],samples[id],'github.com/'+repo)

def eplusplus(s):
    assert s.endswith('\n') and '.' not in s and s[:-1].strip()==s[:-1]
    return 'Display the word ' + s[:-1] + '.\n'
wrap['eplusplus']=eplusplus
labels['eplusplus']=['E++','arvharan/eplusplus']
files['eplusplus']='epprun'
samples['eplusplus']=[('Let n be the 7. Display n.','7\n'),('Repeat 2 times. Display the word red. End repeat.','red\nred\n')]
