import json
def brainrottheo(s):
    assert s.endswith('\n')
    return ''.join('shoutout ('+json.dumps(t,ensure_ascii=False)+');\n' for t in s[:-1].split('\n'))
wrap={'brainrottheo':brainrottheo}
labels={'brainrottheo':['Brainrot (Theothetruenerd)','Theothetruenerd / independent typed interpreter']}
negative={'brainrottheo':'highkey n basic = "not an int";'}
def register(reg):
    reg('brainrottheo','python',['-B','/tools/pulse07e/main.py'],[
      ('highkey y lead_on = "test";\nshoutout leftpilled y rightmaxxer;\nlowkey y lead_on = "test2";\nshoutout leftpilled y rightmaxxer;','test\ntest2\n'),
      ('highkey x basic = 5;\nxs homies 4, 7 no_homo\nrun_a_train_on xs (y) leftpilled\nvibe_check(y ratios x) leftpilled\nshoutout ("larger");\nbig_yikes leftpilled\nshoutout ("smaller");\nrightmaxxer\nrightmaxxer','smaller\nlarger\n'),
      ('xs homies 1, 2, 3 no_homo_tho\nshoutout (bodycount xs);','3\n'),
      (brainrottheo('A "quoted" word\nB\\C\n'),'A "quoted" word\nB\\C\n')
    ],'esolangs.org/w/index.php?title=Brainrot_(Theothetruenerd)&oldid=149366')
