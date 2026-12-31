def program(body):
    return "<program><import id='!std'/>"+body+"</program>\n"
def emit(s):
    return program("<call id='print'><str><![CDATA["+s.replace(']]>',']]]]><![CDATA[>')+"]]></str></call>")
wrap={'xmlang':emit}
labels={'xmlang':['XMLang','Original XMLang tree evaluator / CPython WASI']}
tests=[
(program('<call id="println"><mul><int>6</int><int>7</int></mul></call>'),'42\n'),
(program('<assign id="s"><int>0</int></assign><for id="i"><int>5</int><assign id="s"><add><access id="s"/><access id="i"/></add></assign></for><call id="print"><access id="s"/></call>'),'10'),
(program('<if><eq><str>a</str><str>b</str></eq><call id="print"><int>0</int></call><call id="print"><str>ok</str></call></if>'),'ok'),
(program('<assign id="l"><arr><int>2</int><int>9</int></arr></assign><call id="print"><access id="l"><int>1</int></access></call>'),'9'),
(emit('x "&<\n]]>\n'),'x "&<\n]]>\n')]
def register(reg):
    reg('xmlang','python',['-B','/tools/nova15a/xmlang.py'],tests,'esolangs.org/w/index.php?title=XMLang&oldid=109239')
