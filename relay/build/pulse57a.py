def emit(s):
    assert s.isascii() and '\r' not in s
    parts=s.split('\n')
    return '.eo\n'+''.join('.tm1 "'+x+'\n' for x in parts[:-1])+('.tmc "'+parts[-1]+'\n' if parts[-1] else '')
wrap={'ntroff':emit}
labels={'ntroff':['N/t/roff','GNU troff terminal messages and registers subset / CPython WASI']}
negative='.nr invalid oops\n'
def register(reg):
    reg('ntroff','python',['-B','/tools/pulse57a.py'],[
        ('.nr x 6*7\n.tm \\nx\n','42\n'),
        ('.ds a One\n.as a " two\n.tmc \\*a\n','One two'),
        ('.nr a 4\n.if \\na .tm okay\n.if 0 .tm nope\n','okay\n'),
        (emit(' a\n"abc\\nZ'),' a\n"abc\\nZ')],'www.gnu.org/software/groff/manual/html_node/Debugging.html')
