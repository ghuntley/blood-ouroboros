import re
def obliq(s):
    assert s.isascii()
    reserved=sorted(set(s)&set('"\\\n\r\t'))
    vars={x:'e'+str(i) for i,x in enumerate(reserved)}
    head=''.join('let '+v+' = text_new(1, ascii_char('+str(ord(c))+'));\n' for c,v in vars.items())
    text='&'.join(vars[x] if x in vars else '"'+x+'"' for x in re.findall(r'[^"\\\n\r\t]+|.',s,re.S)) or '""'
    return head+'sys_printText('+text+');\n'
wrap={'obliq':obliq}
labels={'obliq':['Obliq','Independent Obliq text and integer subset / CPython WASI']}
controls=[('let t = "stack"; sys_printText(text_sub(t,1,3)&text_sub(t,0,1));','tacs'),
 ('let c = ascii_char(6*7); sys_printText(text_new(3,c));','***'),
 ('let t = "abc"; sys_printText(text_new(text_length(t),text_char(t,1)));','bbb'),
 ('sys_printText(text_new(1,ascii_char(ascii_val(text_char("A",0))+1)));','B'),
 (obliq('A"b\\c\nx'),'A"b\\c\nx')]
def register(reg):reg('obliq','python',['-B','/tools/atlas21d/obliq.py'],controls,'softwarepreservation.computerhistory.org/modula3/doc/Cardelli-Obliq-1993.pdf')
