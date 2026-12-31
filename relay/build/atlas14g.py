def phile(s):
    t=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t')
    return 'OPEN "stdout.stream";\nWRITE "stdout.stream" "'+t+'";\nCLOSE "stdout.stream";\n'
wrap={'phile':phile}
labels={'phile':['Phile','PythonshellDebugwindow / original Python interpreter']}
def register(reg):
    reg('phile','python',['-B','/tools/atlas14g/main.py'],[
        ('OPEN "n";\nOPEN "stdout.stream";\nWRITE "n" 3;\nWRITE "stdout.stream" READ "n";\nOVERWRITE "n" READ "n" - 1;\nREAD "n" > 0? 3;\nCLOSE "n";\nCLOSE "stdout.stream";','321'),
        ('OPEN "f";\nWRITE "f" "hi";\nWRITE "f" "there";\nCLOSE "f";\nOPEN "f";\nOPEN "stdout.stream";\nWRITE "stdout.stream" READ "f";\nCLOSE "f";\nCLOSE "stdout.stream";','hithere'),
        ('OPEN "stdout.stream";\nWRITE "stdout.stream" 0 + "042";\nCLOSE "stdout.stream";','42'),
        (phile('a"b;///\\\\\n\tz\n'),'a"b;///\\\\\n\tz\n')
    ],'esolangs.org/w/index.php?title=Phile&oldid=110703')
