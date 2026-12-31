def emit(s):
    assert s.isascii() and s.endswith('\n') and '.' not in s
    return 'output string '+s[:-1]+'.\nend program.\n'
wrap={'alimbihnn':emit}
labels={'alimbihnn':['ALIMBIHNN','Independent ALIMBIHNN cells, stack and branching / CPython WASI']}
controls=[
('set cell as 6.\npush onto stack cell.\nset cell as 7.\nmultiply cell by stack.\noutput cell as number.\nend program.','42'),
('set cell as 65.\noutput cell as character.\nincrease cell by 1.\noutput cell as character.\nend program.','AB'),
('set cell as 3.\noutput cell as number.\ndecrease cell by 1.\nif cell is larger than 0:\njump to line 2.;\nend program.','321'),
(emit('a\n# C;  \n'),'a\n# C;  \n')]
def register(reg):
    reg('alimbihnn','python',['-B','/tools/pulse01a.py'],controls,'esolangs.org/w/index.php?oldid=76678')
