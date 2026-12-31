"""SAS DATA _NULL_ programs with exact literal record output."""
def encode(s):
    assert s.isascii() and s.endswith('\n')
    return "data _null_;\nfile relay lrecl=16777216;\n"+''.join("put '"+line.replace("'","''")+"';\n" if line else 'put;\n' for line in s[:-1].split('\n'))+"run;\n"
wrap={'sas':encode}
labels={'sas':['SAS','Independent DATA step subset on CPython WASI']}
controls=[
("data _null_; x=6; y=x*7; put y 2.; run;",'42\n'),
("DATA _null_; do i=1 to 5 by 2; put i 1. @; end; put; run;",'135\n'),
("data _null_; s='cat'; if length(s)=3 then put 'good' @; put '!'; run;",'good!\n'),
(encode("a'b; & % \\ \n\nend\n"),"a'b; & % \\ \n\nend\n")]
def register(reg):
    reg('sas','python',['-B','/tools/atlas26a/sas.py'],controls,'documentation.sas.com/api/collections/pgmsascdc/v_065/docsets/lestmtsref/content/lestmtsref.pdf')
