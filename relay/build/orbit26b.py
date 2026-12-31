"""ProbeVue BEGIN and END execution and formatted output."""
import json
def encode(s):
    assert s.isascii()
    return '@@BEGIN\n{\n printf("%s", '+json.dumps(s)+');\n exit();\n}\n'
wrap={'probevue':encode}
labels={'probevue':['ProbeVue','Independent Vue startup and shutdown probe subset / CPython WASI']}
controls=[
('@@BEGIN { __auto int x; x=6; printf("%d\\n",x*7); }','42\n'),
('@@BEGIN { __auto int a; a=15; if(a>10) { printf("%x",a); } else { printf("low"); } }','f'),
('@@BEGIN { printf("one"); }\n@@END { printf("%s %d","two",12-7); }','onetwo 5'),
(encode('X"%s \\test\n\n'),'X"%s \\test\n\n')]
def register(reg):
    reg('probevue','python',['-B','/tools/orbit26b/probevue.py'],controls,'www.redbooks.ibm.com/redpapers/pdfs/redp4367.pdf')
