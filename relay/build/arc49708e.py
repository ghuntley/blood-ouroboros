def context08(s):
    assert s.endswith('\n')
    s=s[:-1]
    assert "'" not in s and '\n' not in s
    return "sayText'"+s+"'\n\nsayText\n    ! Say\n        '' sName\n        'empty'\n"
wrap={'context08':context08}
labels={'context08':['Context.js','Proposed greeting function subset / CPython WASI']}
negative={'context08':('wrong\nhello\n ! Say\n  sName\n  \'hi\'','unknown function')}
def register(reg):
    reg('context08','python',['-B','/tools/arc49708e/main.py'],[
        ("hi'Jack'\nhi\n    ! Say\n        'Hello ' sName\n        'Hi'","Hello Jack\n"),
        ("test\ntest\n    ! Say\n        'Welcome ' sName\n        'unavailable'","unavailable\n"),
        ("repeat'ABC'\nrepeat\n    ! Say\n        sName '-' sName\n        'no'","ABC-ABC\n")
    ],'esolangs.org/w/index.php?title=Context.js&oldid=91760')
