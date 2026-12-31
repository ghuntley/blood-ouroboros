import json
def vds(s):
    assert s.isascii()
    esc={i:'"@CHR('+str(i)+')"' for i in [*range(32),34,127]}
    return 'WRITE CONSOLE, "'+s.translate(esc)+'"\n'
def genero(s):
    assert s.isascii() and s.endswith('\n')
    return 'MAIN\nDEFINE txt STRING\nLET txt = '+json.dumps(s[:-1])+'\nDISPLAY txt.subString(1,txt.getLength())\nEND MAIN\n'
def qt(s):
    assert s.isascii() and s.endswith('\n')
    return 'print(qsTr("%1").arg('+json.dumps(s[:-1])+'));\n'
def smlsharp(s):
    assert s.isascii()
    esc={i:'\\%03d'%i for i in [*range(32),34,92,127]}
    return 'fun payload r = #text r;\nval _ = print (payload {text="'+s.translate(esc)+'"});\n'
wrap={'qtscript41':qt,'smlsharp41':smlsharp,'genero41':genero,'visualdialog41':vds}
labels={'qtscript41':['Qt Script','Qt Script translation functions and QString.arg / QuickJS WASI'],
        'smlsharp41':['SML#','SML# polymorphic record selector subset / CPython WASI'],
        'genero41':['Genero 4gl','Genero BDL string method chains and DISPLAY / CPython WASI'],
        'visualdialog41':['Visual DialogScript','Visual DialogScript console and string expressions / CPython WASI']}
def register(reg):
    reg('qtscript41','qjs',['--std','--script','/tools/pulse41a/qt.js'],[
        ('print(qsTr("%2 %1 %1").arg("one").arg("two"));','two one one\n'),
        ('var a=[]; for(var i=1;i<4;i++) a.push(qsTranslate("Menu","item %1").arg(i)); print(a.join(","));','item 1,item 2,item 3\n'),
        ('print(qsTrId("status.%1").arg("ok").toUpperCase());','STATUS.OK\n')],
        'codebrowser.dev/qt5/qtscript/src/script/api/qscriptengine.cpp.html')
    reg('smlsharp41','python',['-B','/tools/pulse41a/smlsharp.py'],[
        ('fun pick r = #x r; val _ = print (pick {x="A",z=3} ^ pick {y="B",x="C"});','AC'),
        ('val w = {label="seven"}; val _ = print (Int.toString (String.size (#label w)));','5'),
        ('fun project r = #item r; val p = project {item={a="abc"}}; val _ = print (#a p);','abc')],
        'smlsharp.github.io/en/documents/3.7.1/manual.pdf')
    def bdl(s):return 'MAIN\nDEFINE s STRING\n'+s+'\nEND MAIN'
    reg('genero41','python',['-B','/tools/pulse41a/genero.py'],[
        (bdl('LET s = "AbcDef"\nDISPLAY s.subString(2,4).toUpperCase()'),'BCD\n'),
        (bdl('LET s = "Hello" || "!"\nDISPLAY s.getLength()'),'6\n'),
        (bdl('LET s = "ABC"\nDISPLAY s.toLowerCase() || s'),'abcABC\n')],
        '4js.com/techdocs/fjs-fgl-manual/fgl-topics/c_fgl_datatypes_STRING_methods.html')
    reg('visualdialog41','python',['-B','/tools/pulse41a/vds.py'],[
        ('%A = Hello\nWRITE CONSOLE, @UPPER(%A)@CHR(33)','HELLO!'),
        ('%S = "a,b"\nWRITE CONSOLE, @LEN(%S)','3'),
        ('%B = Mixed\nWRITELINE CONSOLE, @LOWER(%B)"@LEN(%B)"','mixed@LEN(%B)\r\n')],
        'www.dialogscript.com/de/help/key_write')
