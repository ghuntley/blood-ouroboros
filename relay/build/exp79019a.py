D = '__INSERT_TABLE__'


class Source(str):
    pass


def _escape_py_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_js_single(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == "'": out.append("\\'")
        elif c == '"': out.append('\\x22')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _escape_c_str(s):
    out = []
    for c in s:
        o = ord(c)
        if c == '\\': out.append('\\\\')
        elif c == '"': out.append('\\"')
        elif c == '\n': out.append('\\n')
        elif c == '\r': out.append('\\r')
        elif c == '\t': out.append('\\t')
        elif o < 32 or o == 127: out.append('\\x%02x' % o)
        else: out.append(c)
    return ''.join(out)


def _pick_tag(t):
    tag = '~T0~'
    i = 0
    while tag in t:
        i += 1
        tag = '~T%d~' % i
    return tag


def js_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "std.out.puts(('" + _escape_js_single(a) + tag + _escape_js_single(b) + "').split('" + tag + "').join('" + D + "'))\n"


def py_wrap(t):
    assert t.count(D) == 1 and t.isascii()
    a, b = t.split(D)
    tag = _pick_tag(t)
    return "print('" + _escape_py_str(a) + tag + _escape_py_str(b) + "'.replace('" + tag + "', '" + D + "'), end='')\n"


def emit_poryscript(raw):
    assert raw.count(D) == 1 and raw.isascii()
    assert '`' not in raw
    prog = 'raw `' + raw + '`'
    res = Source(prog)
    res.raw = raw
    return res


def emit_quarticc(raw):
    assert raw.count(D) == 1 and raw.isascii()
    left, right = raw.split(D)
    prog = (
        '#include <stdio.h>\n'
        'int main() {\n'
        '    printf("%s", "' + _escape_c_str(left) + D + _escape_c_str(right) + '");\n'
        '    return 0;\n'
        '}\n'
    )
    res = Source(prog)
    res.raw = raw
    return res


labels = {
    'poryscript79019': ['poryscript', 'Gen 3 Pokemon decomp scripting language (script, if/elif/else, while, switch, const, text, movement, mart, mapscripts, raw) / QuickJS WASI'],
    'quarticc79019': ['QuarticC', 'C4 statically-typed C-style language (multi-return, tuples, match expressions, tagged enums, classes, defer, $|>:> bitwise) / QuickJS WASI'],
}

wrap = {
    'poryscript79019': emit_poryscript,
    'quarticc79019': emit_quarticc,
}

tests = {
    'poryscript79019': [
        (
            'const THRESHOLD = 3 + 5\n'
            'script CheckQuest {\n'
            '    lock\n'
            '    if (flag(FLAG_DONE) && var(VAR_SCORE) >= value(THRESHOLD)) {\n'
            '        msgbox("Complete!")\n'
            '    } elif (var(VAR_SCORE) > 0) {\n'
            '        msgbox("In progress.")\n'
            '    } else {\n'
            '        msgbox("Not started.")\n'
            '    }\n'
            '    release\n'
            '}\n',
            'CheckQuest::\n'
            '\tlock\n'
            '\tcheckflag FLAG_DONE\n'
            '\tgoto_if_eq CheckQuest_4\n'
            '\tgoto CheckQuest_2\n'
            'CheckQuest_4:\n'
            '\tcompare_var_to_value VAR_SCORE, 8\n'
            '\tgoto_if_ge CheckQuest_1\n'
            '\tgoto CheckQuest_2\n'
            'CheckQuest_1:\n'
            '\tmsgbox CheckQuest_Text_0\n'
            '\tgoto CheckQuest_3\n'
            'CheckQuest_2:\n'
            '\tcompare VAR_SCORE, 0\n'
            '\tgoto_if_gt CheckQuest_5\n'
            '\tgoto CheckQuest_6\n'
            'CheckQuest_5:\n'
            '\tmsgbox CheckQuest_Text_1\n'
            '\tgoto CheckQuest_3\n'
            'CheckQuest_6:\n'
            '\tmsgbox CheckQuest_Text_2\n'
            'CheckQuest_3:\n'
            '\trelease\n'
            '\treturn\n\n'
            'CheckQuest_Text_0:\n'
            '\t.string "Complete!$"\n\n'
            'CheckQuest_Text_1:\n'
            '\t.string "In progress.$"\n\n'
            'CheckQuest_Text_2:\n'
            '\t.string "Not started.$"\n',
        ),
        (
            'script LoopSwitch {\n'
            '    while (var(VAR_TEMP) != 0) {\n'
            '        switch (var(VAR_TEMP)) {\n'
            '            case 1:\n'
            '            case 2:\n'
            '                addvar(VAR_TOTAL, 1)\n'
            '            default:\n'
            '                break\n'
            '        }\n'
            '    }\n'
            '    end\n'
            '}\n',
            'LoopSwitch::\n'
            'LoopSwitch_1:\n'
            '\tcompare VAR_TEMP, 0\n'
            '\tgoto_if_ne LoopSwitch_2\n'
            '\tgoto LoopSwitch_3\n'
            'LoopSwitch_2:\n'
            '\tswitch VAR_TEMP\n'
            '\tcase 1, LoopSwitch_5\n'
            '\tcase 2, LoopSwitch_5\n'
            '\tgoto LoopSwitch_4\n'
            '\tgoto LoopSwitch_4\n'
            'LoopSwitch_5:\n'
            '\taddvar VAR_TOTAL, 1\n'
            '\tgoto LoopSwitch_4\n'
            'LoopSwitch_4:\n'
            '\tgoto LoopSwitch_1\n'
            'LoopSwitch_3:\n'
            '\tend\n',
        ),
        (
            'movement WalkPath {\n'
            '    walk_left\n'
            '    walk_up * 2\n'
            '    face_down\n'
            '}\n'
            'mart ShopList {\n'
            '    ITEM_POTION\n'
            '    ITEM_POKEBALL\n'
            '}\n'
            'text GreetText {\n'
            '    "Hello, world!\n'
            '     Welcome."\n'
            '}\n'
            'text DebugStr {\n'
            '    ascii"OK"\n'
            '}\n',
            'WalkPath:\n'
            '\twalk_left\n'
            '\twalk_up\n'
            '\twalk_up\n'
            '\tface_down\n'
            '\tstep_end\n\n'
            '\t.align 2\n'
            'ShopList:\n'
            '\t.2byte ITEM_POTION\n'
            '\t.2byte ITEM_POKEBALL\n'
            '\t.2byte ITEM_NONE\n\n'
            'GreetText::\n'
            '\t.string "Hello, world!\\n"\n'
            '\t.string "Welcome.$"\n\n'
            'DebugStr::\n'
            '\t.ascii "OK\\0"\n',
        ),
        (
            'mapscripts Town_MapScripts {\n'
            '    MAP_SCRIPT_ON_RESUME: Town_OnResume\n'
            '    MAP_SCRIPT_ON_FRAME_TABLE [\n'
            '        VAR_TEMP_0, 0 {\n'
            '            setvar(VAR_TEMP_0, 1)\n'
            '        }\n'
            '    ]\n'
            '}\n'
            'script MoveInline {\n'
            '    applymovement(2, moves(walk_left, walk_up * 2))\n'
            '    end\n'
            '}\n',
            'Town_MapScripts:\n'
            '\tmap_script MAP_SCRIPT_ON_RESUME, Town_OnResume\n'
            '\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Town_MapScripts_MAP_SCRIPT_ON_FRAME_TABLE\n\n'
            '\t.byte 0\n\n'
            'Town_MapScripts_MapScript_0:\n'
            '\tsetvar VAR_TEMP_0, 1\n'
            '\treturn\n\n'
            'Town_MapScripts_MAP_SCRIPT_ON_FRAME_TABLE:\n'
            '\tmap_script_2 VAR_TEMP_0, 0, Town_MapScripts_MapScript_0\n'
            '\t.2byte 0\n\n'
            'MoveInline::\n'
            '\tapplymovement 2, MoveInline_Movement_0\n'
            '\tend\n\n'
            'MoveInline_Movement_0:\n'
            '\twalk_left\n'
            '\twalk_up\n'
            '\twalk_up\n'
            '\tstep_end\n',
        ),
    ],
    'quarticc79019': [
        (
            '#include <stdint.h>\n'
            '#include <stdio.h>\n'
            'struct Register {\n'
            '    uint32_t value;\n'
            '};\n'
            'uint32_t crc32_byte(uint32_t val) {\n'
            '    uint32_t crc = 0xFFFFFFFF;\n'
            '    for (int i = 0; i < 4; i++) {\n'
            '        uint32_t b = (val :> (i * 8)) & 0xFF;\n'
            '        crc $= b;\n'
            '        for (int j = 0; j < 8; j++) {\n'
            '            if (crc & 1) crc = (crc :> 1) $ 0xEDB88320;\n'
            '            else crc :>= 1;\n'
            '        }\n'
            '    }\n'
            '    return crc $ 0xFFFFFFFF;\n'
            '}\n'
            'int main() {\n'
            '    Register r = Register{ .value = 0xde\'ad\'be\'ef };\n'
            '    printf("CRC32: 0x%08x\\n", crc32_byte(r.value));\n'
            '    return 0;\n'
            '}\n',
            'CRC32: 0x1a5a601f\n',
        ),
        (
            'namespace Exported {\n'
            '    #include <IO, std/io.hqc>\n'
            '}\n'
            'int, char *GetStatus() {\n'
            '    return 200, "Success";\n'
            '}\n'
            '(int, int) makePair(int a, int b) {\n'
            '    return (a, b);\n'
            '}\n'
            'int main() {\n'
            '    int code, char *msg = GetStatus();\n'
            '    (int, int) p = makePair(3 << 3 + 2, 7);\n'
            '    int bonus = match (code) returning int {\n'
            '        200 => 10;\n'
            '        default => 0;\n'
            '    };\n'
            '    defer IO::qout(" done\\n");\n'
            '    IO::qout("%d:%s:%d:%d", code, msg, p.0, p.1 + bonus);\n'
            '    return 0;\n'
            '}\n',
            '200:Success:26:17 done\n',
        ),
        (
            '#include <stdio.h>\n'
            'enum Result {\n'
            '    Ok(int);\n'
            '    Err;\n'
            '};\n'
            'class Acc {\n'
            '    int sum;\n'
            '    Acc(int init) {\n'
            '        this->sum = init;\n'
            '    }\n'
            '    void add(int x) {\n'
            '        this->sum += x;\n'
            '    }\n'
            '};\n'
            'int main() {\n'
            '    Result r = Result.Ok(15);\n'
            '    Acc acc = Acc(5);\n'
            '    int v = match (r) returning int {\n'
            '        Result.Ok(x) => x;\n'
            '        default => 0;\n'
            '    };\n'
            '    acc.add(v);\n'
            '    int total = for ((int, int) {s, i} = (0, 1); i < 6; i++) returning int {\n'
            '        s += i;\n'
            '    }(s);\n'
            '    printf("sum=%d total=%d\\n", acc.sum, total);\n'
            '    return 0;\n'
            '}\n',
            'sum=20 total=15\n',
        ),
    ],
}

bad = {
    'poryscript79019': 'script Broken {\n    break\n}\n',
    'quarticc79019': 'int main() {\n    int x = ;\n    return 0;\n}\n',
}


def register(reg):
    reg(
        'poryscript79019',
        'qjs',
        ['--std', '--script', '/tools/exp79019a_poryscript79019.js'],
        tests['poryscript79019'],
        'github.com/huderlem/poryscript',
    )
    reg(
        'quarticc79019',
        'qjs',
        ['--std', '--script', '/tools/exp79019a_quarticc79019.js'],
        tests['quarticc79019'],
        'github.com/Youg-Otricked/QuarticC',
    )
