import re
def emit(text):
    assert text.isascii()
    src=' '.join(str(ord(s)) if s in ('"', '\n','\r') else '"'+s+'"' for s in re.findall(r'["\r\n]|[^"\r\n]+',text))
    return src+' reverse var(ch) label(loop) set(ch) get(ch) 0 less goif(end) get(ch) say goto(loop) label(end)\n'
wrap={'echoirember':emit}
labels={'echoirember':['EchoLang (I rember)','Independent EchoLang interpreter / C WASI']}
tests=[
('6 7 multiply shout 10 say','42\n'),
('3 var(n) label(a) set(n) get(n) shout get(n) 1 subtract set(n) get(n) get(n) 0 greater goif(a)','321'),
('5 locate 60 write read 5 add say location shout','A5'),
('gosub(m) gosub(m) goto(skip) label(m) 33 say return label(skip)','!!'),
('5 0 divide shout pop shout','-1-1'),
(emit('x\n"y"\\n'),'x\n"y"\\n')]
def register(reg):
    reg('echoirember','comet15becho',[],tests,'esolangs.org/w/index.php?title=EchoLang_(I_rember)&oldid=185872')
