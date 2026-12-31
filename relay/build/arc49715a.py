import json,re
def phix(s):
    return ' '.join(str(ord(t))+' tochar print' if t in ('"','\n','\t') else '"'+t+'" print' for t in re.split(r'(["\n\t])',s) if t)+'\n'
def dmm(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join('SALAD '+line+'\n' for line in s[:-1].split('\n'))
def ririsu(s):
    return ''.join('['+str(ord(t))+']i' if len(t)==1 and t in '[]\n' or len(t)==1 and not t.isascii() else '['+t+']' for t in reversed(re.split(r'([\[\]\n]|[^\x00-\x7f])',s)) if t)
def zi(s):
    assert s.isascii()
    return '言『'+s.replace('\n','﹨断').replace('\t','﹨表')+'』'
def module(s):
    return 'module main\nimports native.io.output.say\n'+s+'\nend\n'
def nutt(s):
    assert s.endswith('\n')
    return module('\n'.join('say('+json.dumps(l)+')' for l in s[:-1].split('\n')))
wrap={'phixmonti':phix,'dminusminus':dmm,'ririsu':ririsu,'zi497':zi,'nutt':nutt}
labels={'phixmonti':['Phixmonti','Postfix evaluator / CPython WASI'],'dminusminus':['D--','Food command interpreter / CPython WASI'],'ririsu':['Ririsu','Quotation stack evaluator / CPython WASI'],'zi497':['字','Prefix expressions and stack / CPython WASI'],'nutt':['Nutt','Module evaluator / CPython WASI']}
examples={
'phixmonti': [('7 var x x 6 * print','42'),('4 dup + print nl','8\n'),('"ab" "c" chain print','abc')],
'dminusminus':[('TACOS $x 3 NUM\nRAMEN $x 5\nSTEAK $x NUM 8 SALAD yes','yes\n'),('CURRY exit\nSALAD wrong\nSANDWICH exit\nSALAD ok','ok\n'),('TACOS $x red TEXT\nSTEAK $x TEXT red SALAD one,SALAD two','one\ntwo\n')],
'ririsu':[('[8]i[3]i+a','11'),('[go]↠⊕','gogo'),('[x][y]⇄↓','y')],
'zi497':[('言替『211』『1』『x』','2xx'),('推『A』推『B』换扯甲言甲言顶','AB'),('赋甲『abc』言甲','abc')],
'nutt':[(module('vals a=8,b=4\nsay(a*b)'),'32\n'),(module('say("sum="+(3+7))'),'sum=10\n'),(module('say(12-5)'),'7\n')]
}
refs={'phixmonti':'rosettacode.org/wiki/Arithmetic/Integer?oldid=419820#Phixmonti','nutt':'rosettacode.org/wiki/Arithmetic/Integer?oldid=419820#Nutt','dminusminus':'esolangs.org/w/index.php?title=D--&oldid=120923','ririsu':'github.com/kurisuwhyte/ririsu/blob/a57a35396a04e4da133c0cf623665870a84ac95d/lib/interpreter.ex','zi497':'esolangs.org/w/index.php?title=%E5%AD%97&oldid=191805'}
def register(reg):
    for k in labels:reg(k,'python',['-B','/tools/arc49715a.py',k],examples[k],refs[k])
