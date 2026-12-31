import re

def staircase(s):
    assert s.isascii() and '\0' not in s
    *lines,end=s.split('\n')
    return ''.join('\\'+line+'\n.\n' for line in lines)+('\\'+end+'\n,\n' if end else '')

def gaxt(s):
    assert s.isascii() and '\0' not in s
    pieces=[]
    for chunk in re.findall(r"""[^"&'!\s]+|["&'!\s]""",s):
        if chunk in ['"', '&', "'"]:
            pieces.append(str(ord(chunk))+'_$~')
        else:
            if chunk in (' ','!','\n','\t'):chunk="'"+chunk
            pieces.append('"'+chunk+'"~[$~]')
    return ''.join(pieces)+'!\n'

wrap={'staircase':staircase,'gaxt':gaxt}
labels={'staircase':['StairCase','Cell and branch subset / Python WASI'],
        'gaxt':['GAXT','0.2-beta CalcStack subset / Python WASI']}
controls={
'staircase':[('\\Hello\n +4\n.\n','Hillo\n'),
              ('`3\n#\n-1\n!2\n','321'),
              ('`7\n @0\n *@0\n #\n','49'),
              (staircase('hello;\n\n x '),'hello;\n\n x ')],
'gaxt':[('89*$~65_$~!','HA'),
        ('"Hello,\' world\'!"~[$~]!','Hello, world!'),
        ('42+7*?!','42'),
        ('065_[$~]?!','A0'),
        ('3[?1-]?!','3210'),
        ('"abc"~;[$~]!','cba'),
        (gaxt('Hello "you"!\n\'&'), 'Hello "you"!\n\'&')]}
def register(reg):
    for k in wrap:
        reg(k,'python',['-B','/tools/orbit43a/'+k+'.py'],controls[k],'esolangs.org/wiki/'+labels[k][0])
