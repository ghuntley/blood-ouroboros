import json
def deltalang(s):
    return 'var msg <- '+json.dumps(s,ensure_ascii=False)+'; print msg, end <- "";\n'
wrap={'deltalang':deltalang}
labels={'deltalang':['DeltaLang','PSTF / independent Python subset']}
negative={'deltalang':'print succ 1.5;'}
def register(reg):
    reg('deltalang','python',['-B','/tools/nova07c/main.py'],[
      ('var x <- 0; while x < 3 do print x; x <- succ x; end;', '012'),
      ('var a <- 2^3; var b <- 7; swap a,b; if b==8 do print a*6; else print 0; end;', '42'),
      ('print replace "acid", "ci", "n", 3, sep <- ":", file <- "CON" end <- "!";','and:3!'),
      (deltalang('A\n"\\'), 'A\n"\\')
    ],'esolangs.org/w/index.php?title=DeltaLang&oldid=173127')
