def webdna(s):
    assert '[/raw]' not in s.lower()
    return '[text]source=[raw]'+s+'[/raw][/text][source]'
wrap={'webdna':webdna}
labels={'webdna':['WebDNA','WebDNA template contexts / CPython WASI']}
def register(reg):
 reg('webdna','python',['-B','/tools/spire48612a/main.py'],[
 ('[text]city=Rome[/text]Visit [city]','Visit Rome'),
 ('[loop start=1&end=3][math][index]*2[/math]![/loop]','2!4!6!'),
 ('[math show=f]x=6*7[/math][x]','42'),
 (webdna('a[b]c'),'a[b]c')
 ],'docs.webdna.us/commands-contexts/text-manipulation')
