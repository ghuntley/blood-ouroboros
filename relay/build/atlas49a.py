def emit(s,q,fn,out):
    assert s.isascii()
    escape={i:q+'+'+fn+'('+str(i)+')+'+q for i in [*range(32),ord(q),127]}
    return ''.join(out+'('+q+s[i:i+512].translate(escape)+q+')\n' for i in range(0,len(s),512))
def harbour(s):return "PROCEDURE Main()\n"+emit(s,"'",'hb_BChar','OutStd')+'RETURN\n'
def thinbasic(s):return 'Uses "Console"\n'+emit(s,'"','Chr$','Console_Write')
wrap={'harbour':harbour,'thinbasic':thinbasic}
labels={'harbour':['Harbour','Harbour procedure and byte-string subset / CPython WASI'],'thinbasic':['ThinBasic','ThinBasic console and string expression subset / CPython WASI']}
def h(s):return 'PROCEDURE Main()\n'+s+'\nRETURN\n'
def t(s):return 'Uses "Console"\n'+s+'\n'
sample='a\r\n\t"\'\\#_x'
controls={
'harbour':[(h('LOCAL msg := "  abCed "\nOutStd(Upper(hb_BLeft(AllTrim(msg),3)))'),'ABC'),
(h("LOCAL x := hb_BChar(64+2)\nx := x + Lower(x)\nOutStd(x)"),'Bb'),
(h("OutStd(hb_BChar(hb_BLen('abc')+64))"),'C'),(harbour(sample),sample)],
'thinbasic':[(t('String s = "draft"\nConsole_Write(UCase$(StrReverse$(s)))'),'TFARD'),
(t('String a = "A"\na = a + Chr$(65+1)\nConsole_WriteLine(a,LCase$(a))'),'ABab\r\n'),
(t('Console_Write(Left$("abcdef",Len("hi")))'),'ab'),(thinbasic(sample),sample)]}
refs={'harbour':'harbour.github.io/doc/harbour.html','thinbasic':'www.thinbasic.com/public/products/thinBasic/help/html/console_writeline.htm'}
def register(reg):
    for name in wrap:reg(name,'python',['-B','/tools/atlas49a.py',name],controls[name],refs[name])
