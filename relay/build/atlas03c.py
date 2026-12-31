esc={i:'\\%02X'%i for i in [*range(32),34,63,92,127]}
def form(fields,*problems):
    return 'Please fill out the following form.\n'+fields+'\nCalculator section.\n\n'+'\n\n'.join(
        '(%d) Evaluate %s. %s.\n'%(i,e,m)+'\n'.join(k+'. '+v for k,v in zip('abcd',answers))
        for i,(e,m,*answers) in enumerate(problems,1))+'\n'
def satire(s):
    assert s.isascii()
    return form('text: "'+s.translate(esc)+'"',('3 * 7','Round up','["no",0,]','([] # text) # 21','["no",1,]','["no",None-of-the-above,]'))
wrap={'satire':satire}
labels={'satire':['SATire','Calculator questions and stack answers subset / CPython WASI']}
tests=[
 (form('n: 3',('n','Round up','([] # n) # 1','([] # n) # 2','([] # n) # 3','[0,0,]'),
       ('1','Round to the nearest tenth','(([] # (n - 1)) # "n") # 1','[0,2,]','[0,3,]','[0,4,]'),
       ('n','Round to the nearest integer','[0,0,]','[1,1,]','[1,2,]','[0,None-of-the-above,]')),'321'),
 (form('b: true',('b ??X (3 & 5)','Round up','[42,false,]','[0,false,]','[1,true,]','[3,0,]')),'42'),
 (form('s: "hi"',('0','Round up','[0,1,]','[1,2,]','[2,3,]','([] # (s + 33)) # None-of-the-above')),'hi!'),
 (satire('abc"?|(hello?|)\\\n'),'abc"?|(hello?|)\\\n')]
def register(reg):
    reg('satire','python',['-B','/tools/atlas03c/satire.py'],tests,'esolangs.org/w/index.php?title=SATire&oldid=153640')
