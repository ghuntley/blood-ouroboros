import re
def describish(s):
    code=['Start to write.','To write:','Say mark is a character.']
    for t in re.findall(r'[^"()\n]+|["()\n]',s):
        if t in ('"','\n','(',')'):
            code.extend(["Set mark's code to "+str(ord(t))+'.','Output one character from mark.'])
        else:code.append('Output a text from "'+t+'".')
    return '\n'.join(code)+'\n'
wrap={'describish':describish}
labels={'describish':['Describish','Typed English imperative subset / CPython WASI']}
negative={'describish':('Start to run.\nTo run:\nSay a is an integer.\nSet a to "x".','type mismatch')}
def register(reg):
    reg('describish','python',['-B','/tools/spire48608c/main.py'],[
        ('Start to test.\nTo test:\nSay n is an integer.\nSet n to 6.\nMultiply n by 7.\nOutput an integer from n.','42'),
        ("Start to test.\nTo test:\nSay s is a text.\nSet s to \"hi\".\nOutput an integer from s's length.\nOutput one character from s.",'2h'),
        ('Start to run.\nTo run:\nSay n is an integer.\nRepetition will start here.\nAdd 1 to n.\nOutput an integer from n.\nIf n is not equal to 3 then repeat again.','123'),
        (describish('hi "Tom"\n'),'hi "Tom"\n')
    ],'esolangs.org/w/index.php?title=Describish&oldid=58025')
