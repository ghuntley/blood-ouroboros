def encode(s):
    esc=str.maketrans({"'":"\\'","\\":"\\\\","\n":"\\n","\r":"\\r","\t":"\\t"})
    return "System.debug('"+s.translate(esc)+"');\n"
wrap={'apex':encode}
labels={'apex':['Apex','Salesforce Apex anonymous block subset / CPython WASI']}
controls=[
    ("String name = 'Jane'; System.debug('Hi '+name.toUpperCase());", 'Hi JANE'),
    ("Integer k = 7; k = k * 6; System.debug(k);", '42'),
    ("String title = '  START  '; System.debug(title.trim().toLowerCase().substring(1,4));",'tar')]
def register(reg):
    reg('apex','python',['-B','/tools/orbit46b/apex.py'],controls,'trailhead.salesforce.com/content/learn/projects/quick-start-apex-coding-for-admins/execute-anonymous-blocks')
