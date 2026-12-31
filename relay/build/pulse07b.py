def program(body):return '<set><main><function>'+body+'</function></set>\n'
def ehtml(s):
    assert s.endswith('\n') and '"' not in s
    return program(''.join('<print>"'+t+'"</print>' for t in s[:-1].split('\n')))
wrap={'ehtml':ehtml}
labels={'ehtml':['EHTML','CadenC / independent tag interpreter']}
negative={'ehtml':program('<print><not-defined></print>')}
def register(reg):
    reg('ehtml','python',['-B','/tools/pulse07b/main.py'],[
      (program('<print>"Hello, World!"</print>'),'Hello, World!\n'),
      (program('<set><x>6</set><multiply-to><x>7</multiply-to><print><x></print>'),'42\n'),
      (program('<set><n>1</set><while><function><return><less><n>4</less></return></function><function><print><n></print><add-to><n>1</add-to></function></while>'),'1\n2\n3\n'),
      (program('<if><is-letters>"hi"</is-letters><function><print><to-uppercase>"yes"</to-uppercase></print></function></if>'),'YES\n'),
      (ehtml('tabs\tand <tags>\n'),'tabs\tand <tags>\n')
    ],'esolangs.org/w/index.php?title=EHTML&oldid=132974')
