def source(s):
    assert s.isascii() and '\0' not in s
    # Avoid multiplying slashes in outer languages. Select markers outside
    # the original program and the relay table alphabet, restore in Onecode.
    pool=iter(ch for ch in '|@?/$`~^!#&' if ch not in s)
    esc={'\\':'\\\\','"':'\\"','\n':'\\n','\r':'\\r','\t':'\\t'}
    convert=''
    for ch in ('\\','"','\n'):
        if ch not in s:continue
        marker=next(pool,None)
        if marker is None:break
        esc[ch]=marker
        convert+='if(v='+str(ord(marker))+')goto esc'+str(ord(ch))+';'
    cases=''.join('esc'+str(ord(ch))+':v~'+str(ord(ch))+';goto emit;' for ch in esc if len(esc[ch])==1)
    text=s.translate(str.maketrans(esc))
    return ('i~0;*i~"'+text+'";read:v~*i;if(!v)goto done;'+convert+
            'emit:putc(v);i~i+1;goto read;'+cases+'done:\n')
wrap={'onecodeferg':source}
labels={'onecodeferg':['Onecode (Fergusq)','Standalone Onecode expressions, memory and labels / Rust WASI']}
controls=[
 ('i~2;*i~[20,21,1];putn(*i+*(i+1)+*(i+2));','42'),
 ('i~1;v~1;repeat:v~v*i;i~i+1;if(i<6)goto repeat;putn(v);','120'),
 ("p~0;*p~'a';*(p+1)~*p+1;putc(*(p+1));",'b'),
 (source('A"B\\C\n'),'A"B\\C\n')]
def register(reg):
    reg('onecodeferg','orbit02c',[],controls,'esolangs.org/w/index.php?title=Onecode_(Fergusq)&oldid=53784')
