from html import escape
import re
def chart(nodes):
    return '<?xml version="1.0"?>\n<flowgorithm fileversion="2.11"><attributes/><function name="Main" type="None" variable=""><parameters/><body>'+nodes+'</body></function></flowgorithm>\n'
def output(expr,nl=False):
    return '<output expression="'+escape(expr).replace(chr(36), '&#36;')+'" newline="'+str(nl)+'"/>'
def flowgorithm(s):
    items=re.findall(r'[^"\x00-\x1f]+|.',s,re.S)
    expr=' & '.join('ToChar('+str(ord(t))+')' if t[0]=='"' or ord(t[0])<32 else '"'+t+'"' for t in items)
    return chart(output(expr or '""'))
def declare(n):
    return '<declare name="'+n+'" type="Integer" array="False" size=""/>'
wrap={'flowgorithm':flowgorithm}
labels={'flowgorithm':['Flowgorithm','Flowgorithm 2.11 XML control flow subset / CPython WASI']}
cases=[
(chart(declare('i')+'<for variable="i" start="3" end="1" direction="dec" step="1">'+output('i')+'</for>'),'321'),
(chart(declare('x')+'<assign variable="x" expression="6*7"/><if expression="x = 42"><then>'+output('"ok " & ToString(x)',True)+'</then><else>'+output('"no"')+'</else></if>'),'ok 42\n'),
(chart(declare('a')+'<assign variable="a" expression="1"/><while expression="a &lt; 4">'+output('ToChar(a+64)')+'<assign variable="a" expression="a + 1"/></while>'),'ABC'),
(flowgorithm('a"bc\n&<>\\d\n'),'a"bc\n&<>\\d\n')]
def register(reg):
    reg('flowgorithm','python',['-B','/tools/orbit07c/flowgorithm.py'],cases,'flowgorithm.org/documentation/operators.html')
