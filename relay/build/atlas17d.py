def yugoslavic(s):
    assert s.isascii()
    text=s.translate({k:f'\\x[{k:04X}]' for k in (*range(32),34,92,123,125,127)})
    return 'Почните са 0.\nИзлаз "'+text+'", без прелома реда.\nЗаврљим.\n'
labels={'yugoslavic':['Yugoslavic','PSTF / CPython WASI']}
wrap={'yugoslavic':yugoslavic}
def register(reg):
    reg('yugoslavic','python',['-B','/tools/atlas17d/main.py'],[
        ('Почните са 0.\nИзлаз "Здраво свете!".\nЗаврљим.', 'Здраво свете!\n'),
        ('Почните са 0.\nДекларишите променљиву x и доделите вредност 6.\nПретворите x у x помножите 7.\nИзлаз "x={x}".\nЗаврљим.', 'x=42\n'),
        ('Почните са 0.\nИзлаз 10 није мање од 7.\nИзлаз 5 већи од 10.\nЗаврљим.', 'истина\nлажан\n'),
        (yugoslavic('hi "{x}"\\\n'),'hi "{x}"\\\n')
    ],'esolangs.org/w/index.php?title=Yugoslavic&oldid=155184')
