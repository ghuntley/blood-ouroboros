def encode(s):
    assert s.isascii() and s.endswith('\n') and '|' not in s
    lines=s[:-1].split('\n')
    assert all(x and x.isprintable() and x.strip()==x for x in lines)
    return 'pipe '+''.join('literal '+x+'|' for x in reversed(lines))+'console\n'
wrap={'cmspipes':encode}
labels={'cmspipes':['CMS Pipelines','Linear PIPE record-processing interpreter / CPython WASI']}
controls=[
 ('pipe literal Bee | literal Apple | locate /ee/ | xlate upper | console','BEE\n'),
 ('pipe literal Banana|literal Apple|literal Apple|unique|drop 1|console','Banana\n'),
 ('PIPE LITERAL amber|LITERAL red|LITERAL tan|sort|take 2|CONSOLE','amber\nred\n'),
 ('pipe literal cat|change /a/o/|xlate upper|console','COT\n'),
 (encode('one\ntwo\n'),'one\ntwo\n')]
reject='pipe literal no|unknown|console'
def register(reg):reg('cmspipes','python',['-B','/tools/nova19a/cms.py'],controls,'publib.boulder.ibm.com/epubs/pdf/hcsh1c00.pdf')
