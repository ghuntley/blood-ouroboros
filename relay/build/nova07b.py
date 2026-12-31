def codesick(s):
    assert not s.endswith('\\')
    return 'codesick out "'+s.replace('"','\\"')+'" * halt;\n'
wrap={'codesick':codesick}
labels={'codesick':['Codesick','TBPO / independent Python interpreter']}
negative={'codesick':'dup codesick out bad * *; dup codesick out bad * *;'}
def register(reg):
    reg('codesick','python',['-B','/tools/nova07b/main.py'],[
        ('codesick f oo foo fail; foo codesick f zz zz fail; zz codesick out yes * halt; fail codesick out no * halt;', 'yes'),
        ('codesick a b z next; next codesick ab c z third; third codesick x y a z a; abc codesick out 42 * halt;', '42'),
        ('codesick out 4 * next; next codesick out 2 * *;', '42'),
        (codesick('a;\n\\"x"'),'a;\n\\"x"')
    ],'esolangs.org/w/index.php?title=Codesick&oldid=158921')
