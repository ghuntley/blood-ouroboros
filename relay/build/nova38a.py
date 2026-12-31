def thuelike(s):
    # Encode one '1' with a NOT gate. The rest of the ΙΧΘΥΣ program
    # uses only Greek instructions, digits, periods and LF.
    assert '1' in s and not set('?!^-<>=()').intersection(s)
    return s.replace('1','!0',1)
wrap={'thuelike':thuelike}
labels={'thuelike':['ThueLike','Random rewrite logic, delay and conversion subset / CPython WASI']}
def register_thue(reg):
    reg('thuelike','python',['-B','/tools/nova38a/thue.py'],[
        ('_11=01-10!1','1010'),('4B1111','15'),('!_1()1','0'),
        ('_0?','0'),(thuelike('Ι1ΧιιΘ\n'),'Ι1ΧιιΘ\n')],'esolangs.org/wiki/ThueLike')

def moed(s):
    return '(&'+s.translate({34:')84*2+,(&',40:')85*,(&',41:')85*1+,(&',10:')55+,(&'})+')@\n'
def mg(s):
    assert '"' not in s
    return '"'+s+'"`\n'
wrap.update(moed=moed,magnesium=mg)
labels.update(moed=['Moed','A1 stack, specials and matrix subset / CPython WASI'],
              magnesium=['Magnesium','Scalar stack subset / CPython WASI'])

def register(reg):
    register_thue(reg)
    tests={'moed':[('67*.','42'),('711~|~11~^~.','7'),('("Hi),,','Hi'),('27-.','5')],
           'magnesium':[('67*`','42'),('"12"Z3+`','15'),('"a""b"+`','ab'),('92+~:`-`','7-7')]}
    for name in tests:
        s="test\n(1)"
        reg(name,'python',['-B','/tools/nova38a/'+name+'.py'],tests[name]+[(wrap[name](s),s)],'esolangs.org/wiki/'+labels[name][0])
