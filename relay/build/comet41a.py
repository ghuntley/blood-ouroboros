import nova41a
def stage(source,code):
    item=nova41a.Program(code)
    item.ph=source.ph
    return item
def hecl(s):
    assert s.endswith('\n') and not set(s[:-1]).intersection('{}\n')
    return stage(s,'puts {'+s[:-1]+'}\n')
def kylin(s):
    assert not set(s).intersection('"\n\\')
    return stage(s,'class Main {\nmain() {\nprint("'+s+'", end = "");\n}\n}\n')
def obython(s):
    assert s.endswith('\n')
    arg=s[:-1].replace('\\','\\\\').replace("'", "\\'").replace('"','\\x22').replace('\n','\\n').replace('{','\\x7b').replace('}','\\x7d')
    return stage(s,"Program(code=[Print(String(value='"+arg+"'))]).value()\n")
def iw(s):
    assert s.endswith('\n') and not set(s[:-1]).intersection('"\n')
    return stage(s,nova41a.console('PRINT "'+s[:-1]+'"'))
wrap={'hecl':hecl,'obython':obython,'kylin':kylin}
labels={'hecl':['hecl','Hecl command and control subset / CPython WASI'],
        'kylin':['Kylin','Kylin main and list subset / CPython WASI'],
        'obython':['Obython','Obython object expression subset / CPython WASI']}
def register(reg):
    reg('hecl','python',['-B','/tools/comet41a/hecl.py'],[
        ('set rating 10\nputs "Rating: [set rating]"','Rating: 10\n'),
        ('set i 0\nwhile { < $i 3 } {\nputs "i=$i"\nincr $i\n}','i=0\ni=1\ni=2\n'),
        ('if { < 5 9 } { puts [+ 2 [+ 3 4]] } else { puts wrong }','9\n'),
        ('puts {literal $value [string]}','literal $value [string]\n')],'hecl.org/examples/')
    def obj(s):return 'code = Program(code=['+s+'])\ncode.value()'
    reg('obython','python',['-B','/tools/comet41a/obython.py'],[
        (obj('Print(Add(a=Number(value=35),b=Number(value=7)))'),'42\n'),
        (obj('If(condition=Equal(a=Number(value=1), b=Number(value=1)), program=Program(code=[Print("yes")]))'),'yes\n'),
        (obj('Assign(variable="n",value=3),While(condition=GreaterThan(a=Get(variable="n"),b=0),code=Program(code=[Print(Get(variable="n")),Assign(variable="n",value=Subtract(a=Get(variable="n"),b=1))]))'),'3\n2\n1\n')],'esolangs.org/wiki/Obython')
    def main(s):return 'class Main {\nmain() {\n'+s+'\n}\n}'
    reg('kylin','python',['-B','/tools/comet41a/kylin.py'],[
        (main('list nums = [1,2]; nums.append(3); print(nums);'),'[1, 2, 3]\n'),
        (main('list nums = [1,2,3]; last = nums.pop(-1); print(last, nums, sep=":", end="!");'),'3:[1, 2]!'),
        (main('list x = [1,2]; x.delete(-1); x.append(4); print("x=" + x);'),'x=[1, 4]\n')],'esolangs.org/wiki/Kylin')
