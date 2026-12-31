"""Upstream Mako, limited to the template route."""
import json
def encode(s):
    assert s.isascii()
    return '${' + json.dumps(s).replace('%>',r'\x25>').replace('</',r'\x3c/') + ' | n}'
wrap={'mako':encode}
labels={'mako':['Mako','Mako 1.4.3 with MarkupSafe 3.0.2 / CPython WASI']}
controls=[
 ('% for i in range(4):\n${i*i}\n% endfor\n','0\n1\n4\n9\n'),
 ('<%def name="twice(x)">${x+x}</%def>${twice(21)}','42'),
 ('${"<p>" | h}','&lt;p&gt;'),
 ('% if 3 > 4:\nA\n% else:\nB\n% endif\n','B\n'),
 (encode('ab\n"\\<%text>\n${42}%>'),'ab\n"\\<%text>\n${42}%>')]
def register(reg):
    reg('mako','python',['-B','/tools/atlas36a/driver.py'],controls,'pypi.org/project/Mako/1.4.3/')
