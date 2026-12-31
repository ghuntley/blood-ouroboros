import json
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return 'data = '+json.dumps(s[:-1])+'; info data;\n'
labels={'delugelang':['Deluge','Independent Zoho Deluge list, text and arithmetic subset / CPython WASI']}
wrap={'delugelang':emit}
controls=[
 ('items = {2,4,6}; total = 0; for each i in items { total = total + i; } info total;','12\n'),
 ('items = {"abc","def"}; info items.get(1).toUpperCase(); info items.size();','DEF\n2\n'),
 ('name = "  abc "; info name.trim().length();','3\n'),
 ('info "Sum " + (4 + 6 * 2);','Sum 16\n'),
 (emit('hi "abc"\nsecond\\n\n'),'hi "abc"\nsecond\\n\n')]
def register(reg):reg('delugelang','python',['-B','/tools/nova14c/deluge.py'],controls,'zoho.com/deluge/help/list-manipulations/for-each-element.html')
