import teamrustbe,json
class Program(str):pass
def snail(s):
    assert s.isascii() and not set(s).intersection('\n\r"[]')
    result=Program('OUTPUT '+s)
    result.ph=s
    return result
def console(s):
    return 'OPENCONSOLE\n'+s+'\nCLOSECONSOLE\nEND\n'
def iw(s):
    assert s.isascii() and not set(s).intersection('\n\r"')
    result=Program(console('PRINT "'+s+'",'))
    result.ph=s.ph
    return result
def jsonata(program):
    # The existing Parenthesis Hell producer computes its runtime table.
    # Concatenate surrounding source without decoding the generated table.
    before,after=program.split(str(program.ph))
    return teamrustbe.safe(before)+' & '+teamrustbe.jsonata(program.ph).strip()+' & '+teamrustbe.safe(after)+'\n'
wrap={'graysnail':snail,'iwbasic':iw}
labels={'graysnail':['Gray Snail','Gray Snail four-command interpreter / CPython WASI'],
        'iwbasic':['IWBASIC','IWBASIC console subset / CPython WASI']}
def register(reg):
    reg('graysnail','python',['-B','/tools/nova41a/main.py'],[
        ('POP x y "Hello world"\nOUTPUT "[y][x]"','ello worldH'),
        ('POP x rest abc\nGOTO yes [x] a\nOUTPUT wrong\nyes\nOUTPUT [rest]','bc'),
        ('POP x s xabc\nPOP x r x\nloop\nPOP c s [s]\nPOP x r x[c][r]\nGOTO done [s] ""\nGOTO loop a a\ndone\nOUTPUT [r]','cba'),
        ('OUTPUT old\nINPUT x\nOUTPUT [x]end','oldend')],'esolangs.org/wiki/Gray_Snail')
