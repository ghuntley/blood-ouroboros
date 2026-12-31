import json
def asrl(s):
    assert '\n' not in s
    return '='+s+'\n::'
def dirac(s):
    assert '\x00' not in s and s.isascii()
    return '34I,'.join('"'+x+'"[#][I,]F#$' for x in s.split('"'))
def tn(s):
    assert '</rt>' not in s
    return '<ruby>print<rt><ruby>str<rt>'+s+'</rt></ruby></rt></ruby>'
def zy(s):
    return 'ENV <- System\ndo Main\nPRINT '+json.dumps(s)+'\nend\n'
def zh(s):
    return '打印 '+json.dumps(s,ensure_ascii=False)+'\n'
wrap=dict(asrl60=asrl,dirac60=dirac,topnote=tn,zyxonia=zy,zhwen60=zh)
labels={
'asrl60':['ASRL?','Label and replace-one rewriting / CPython WASI'],
'dirac60':['Dirac','Dirac integer, bytes, stack and lambda subset / CPython WASI'],
'topnote':['TopNote','Nested ruby expression and variable subset / CPython WASI'],
'zyxonia':['Zyxonia','System environment, typed assignment and condition subset / CPython WASI'],
'zhwen60':['^中文','Chinese labels, conditions, assignments, jumps and arithmetic subset / CPython WASI']}
def u(f,body):return '<ruby>'+f+'<rt>'+body+'</rt></ruby>'
def main(s):return 'ENV <- System\ndo Main\n'+s+'\nend'
samples={
'asrl60':[('=abc\nb=xx\n::','axxc'),('=xyx\nx=Q\n::','Qyx'),('=ab\nw=last\na=oops\n!last\nb=B\n::','aB')],
'dirac60':[('6 7*I;','42'),('H41#I,1+I,','AB'),('1[#0C>][1-]F#I;','0'),('5[2*]!I;','10'),(dirac('a"bc'),'a"bc')],
'topnote':[(u('print',u('sum','3,'+u('mult','6,7'))),'45'),(u('define','X,"hi"')+' '+u('print',u('join','X,"!"')),'hi!'),(u('print',u('mod','19,5')),'4')],
'zyxonia':[(main('LET x(INT) <- 6\nPRINT x*7'),'42'),(main('LET a(STRING) <- "hi"\nPRINT a+"!"'),'hi!'),(main('IF(4>5){PRINT 5}ELSE{PRINT 9}'),'9')],
'zhwen60':[('将 x 设置为 4\n将数学 y 设置为 x * 7\n输出 y','28'),('将 x 设置为 3\n标签 loop\n输出 x\n将数学 x 设置为 x-1\n如果 x > 0\n跳 标签 loop','321'),('如果 1 = 2\n打印 "bad"\n打印 "好"','好')]}
bad={'asrl60':'x=missing','dirac60':'1+','topnote':u('print','undefined'),'zyxonia':'PRINT 1','zhwen60':'跳 标签 nowhere'}
def register(reg):
    from urllib.parse import quote
    for key,(name,_) in labels.items():
        reg(key,'python',['-B','/tools/spire48660a.py',key],samples[key],'esolangs.org/wiki/'+quote(name))
def nggyu(s):
    parts=s.split('"')
    return '"'+parts[0]+'"'+''.join('34{+"'+x+'"+' for x in parts[1:])+'H'
wrap['nggyu']=nggyu
labels['nggyu']=['NGGYU','Golfing stack and Unicode conversion subset / CPython WASI']
samples['nggyu']=[('6 7*H','42'),('65{66{+','AB'),('2 "bear"S','a'),('9;*','81'),(nggyu('a"b'),'a"b')]
bad['nggyu']='2+'
