from xml.sax.saxutils import escape
def xpml17(s):
    escaped=escape(s,{'"':'&quot;', '\n':'&#10;', '\r':'&#13;', '\t':'&#9;'})
    return '<program><main><print literal="'+escaped+'"/></main></program>\n'
wrap={'xpml17':xpml17}
labels={'xpml17':['XPML17','actuallyallama / independent Python interpreter']}
def register(reg):
    def program(s):
        return '<program><main arg0="int">'+s+'</main></program>'
    reg('xpml17','python',['-B','/tools/orbit14b/main.py','7'],[
        (program('<do l="arg0" op="*" rlit="6"/><print var="arg0"/>'),'42'),
        (program('<while l="arg0" op="&gt;" rlit="4"><print var="arg0" literal=";"/><do l="arg0" op="-" rlit="1"/></while>'),'7;6;5;'),
        (program('<!-- comment --><if l="arg0" op="!=" rlit="7"><print literal="bad"/></if><if l="arg0" op="=" rlit="7"><print literal="yes"/></if>'),'yes'),
        (xpml17('x<&>\n"π\t'),'x<&>\n"π\t')
    ],'esolangs.org/w/index.php?title=XPML17&oldid=191541')
