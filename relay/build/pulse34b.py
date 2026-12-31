def encode(s):
    q=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
    return 'Report{finalize(){String m="'+q+'";printed(m);0=1;}}'
wrap={'unfedern':encode}
labels={'unfedern':['Unfedern','Unfedern retroactive assertions and finalization / CPython WASI']}
controls=[
 ('One { finalize(){ int x=65; 1=sign(x+1); printed(x); 1=0; printed(x); }}','A'),
 ('Seal { String x; finalize(){ x="ok";x="ok";printed(x);x="stop";printed(x); }}','ok'),
 ('Late {finalize(){String s="test";printed(s); int y=7*10; printed(y); 0=sign(y);}}','testF'),
 (encode('a\n"\\'),'a\n"\\')]
def register(reg):
 reg('unfedern','python',['-B','/tools/pulse34b/run.py'],controls,'esolangs.org/w/index.php?title=Unfedern&oldid=58634')
