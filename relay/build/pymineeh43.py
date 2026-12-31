import re
def httplang(s):
    assert s.endswith('\n') and not any(c in s[:-1] for c in (' ','"','<','>','==','!=','\n'))
    return 'show "'+s[:-1]+'"\n'
def golfish_tight(s):
    op={'"':'b3*1+',"'":'3d*',' ':'48*','\n':'a'}
    assert '`' not in s
    return ''.join(op.get(t,"'"+t+"'") for t in re.split("([\"' \\n])",s) if t)+'rH\n'
wrap={'httplang':httplang}
labels={'httplang':['httplang','Max00355/HTTPLang']}
files={'httplang':'run'}
samples={'httplang':[('set STATUS "ok"\nshow STATUS\n','ok\n'),('show "abc"\nshow "xyz"\n','abc\nxyz\n')]}
def register(reg):
    reg('httplang','python',['-B','/tools/pymineeh43/run.py'],samples['httplang'],'github.com/Max00355/HTTPLang')
