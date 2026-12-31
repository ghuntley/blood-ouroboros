"""Wave 670 Lane 07 (`exp67007`): 6 distinct publicly specified languages."""

import json

MARKER = '__INSERT_TABLE__'


class Source(str):
    def __new__(cls, src, raw, k):
        obj = super().__new__(cls, src)
        obj.raw = raw
        obj.k = k
        return obj


def _src(s, raw, k):
    assert isinstance(s, str) and s.isascii()
    assert s.count(MARKER) == 1
    return Source(s, raw, k)


def _split_raw(raw):
    assert raw.count(MARKER) == 1, f'Expected 1 {MARKER}, found {raw.count(MARKER)}'
    return raw.split(MARKER, 1)


def _chunk(raw, n=16000):
    return [raw[i:i + n] for i in range(0, len(raw), n)] or ['']


def _esc_dq(s):
    out = []
    for ch in s:
        o = ord(ch)
        if ch == '\\':
            out.append('\\\\')
        elif ch == '"':
            out.append('\\"')
        elif ch == '\n':
            out.append('\\n')
        elif ch == '\r':
            out.append('\\r')
        elif ch == '\t':
            out.append('\\t')
        elif o < 32 or o == 127:
            out.append(f'\\x{o:02x}')
        else:
            out.append(ch)
    return ''.join(out)


def _esc_xml(s):
    return (
        s.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('\r', '&#13;')
    )


def _esc_jevko(s):
    return s.replace('`', '``').replace('[', '`[').replace(']', '`]')


# ---------------------------------------------------------------------------
# Emitters (wrap)
# ---------------------------------------------------------------------------

def emit_maria(raw):
    pre, post = _split_raw(raw)
    src = f'<interface><emit>{_esc_xml(pre)}{MARKER}{_esc_xml(post)}</emit></interface>\n'
    return _src(src, raw, 'maria67007')


def emit_jevko(raw):
    pre, post = _split_raw(raw)
    src = f'@emit\nchunk[{_esc_jevko(pre)}]chunk[{MARKER}]chunk[{_esc_jevko(post)}]'
    return _src(src, raw, 'jevko67007')


def emit_hls(raw):
    pre, post = _split_raw(raw)
    parts = ['#EXTM3U\n']
    for c in _chunk(pre):
        parts.append(f'#EXT-X-RAW "{_esc_dq(c)}"\n')
    parts.append(f'#EXT-X-RAW "{MARKER}"\n')
    for c in _chunk(post):
        parts.append(f'#EXT-X-RAW "{_esc_dq(c)}"\n')
    return _src(''.join(parts), raw, 'hls67007')


def emit_fen(raw):
    pre, post = _split_raw(raw)
    parts = []
    for c in _chunk(pre):
        parts.append(f'#EMIT "{_esc_dq(c)}"\n')
    parts.append(f'#EMIT "{MARKER}"\n')
    for c in _chunk(post):
        parts.append(f'#EMIT "{_esc_dq(c)}"\n')
    return _src(''.join(parts), raw, 'fen67007')


def emit_axt(raw):
    pre, post = _split_raw(raw)
    parts = []
    for c in _chunk(pre):
        parts.append(f'#!EMIT "{_esc_dq(c)}"\n')
    parts.append(f'#!EMIT "{MARKER}"\n')
    for c in _chunk(post):
        parts.append(f'#!EMIT "{_esc_dq(c)}"\n')
    return _src(''.join(parts), raw, 'axt67007')


def emit_dylannet(raw):
    pre, post = _split_raw(raw)
    parts = ['class public Emit\n  method public static void main()\n']
    for c in _chunk(pre):
        parts.append(f'    Console::Write("{_esc_dq(c)}")\n')
    parts.append(f'    Console::Write("{MARKER}")\n')
    for c in _chunk(post):
        parts.append(f'    Console::Write("{_esc_dq(c)}")\n')
    parts.append('  end method\nend class\n')
    return _src(''.join(parts), raw, 'dylannet67007')


wrap = {
    'maria67007': emit_maria,
    'jevko67007': emit_jevko,
    'hls67007': emit_hls,
    'fen67007': emit_fen,
    'axt67007': emit_axt,
    'dylannet67007': emit_dylannet,
}

labels = {
    'maria67007': ['MARIA XML', 'MARIA Model-based Language for Interactive Applications XML UI spec / CPython WASI'],
    'jevko67007': ['Jevko', 'Jevko minimal backtick-escaped tree/data notation (jevko.org) / CPython WASI'],
    'hls67007': ['HTTP Live Streaming', 'IETF RFC 8216 HTTP Live Streaming Extended M3U playlist language / CPython WASI'],
    'fen67007': ['Forsyth-Edwards Notation', 'Standard chess board Forsyth-Edwards Notation (FEN) validator & analyzer / CPython WASI'],
    'axt67007': ['axt-format', 'UCSC/LASTZ pairwise DNA genome alignment format (.axt) analyzer / CPython WASI'],
    'dylannet67007': ['Dylan.NET', 'Dylan Borg imperative/OO .NET language (#refasm/namespace/class/method) / CPython WASI'],
}

bad = {
    'maria67007': '<wrong_root><output id="x"/></wrong_root>\n',
    'jevko67007': 'key [unclosed value\n',
    'hls67007': '#EXTM3U\n#EXT-X-TARGETDURATION:5\n#EXTINF:9.0,\nseg0.ts\n',
    'fen67007': '8/8/8/8/8/8/8/8 w - - 0 1\n',
    'axt67007': '0 chr1 1 5 chr2 1 5 + 100\nACGT\nACG\n',
    'dylannet67007': 'class public Bad\n  method public static void main()\n    Console::WriteLine(missing_var)\n  end method\nend class\n',
}


# ---------------------------------------------------------------------------
# Positive controls (>= 3 unrelated + 1 wrap roundtrip per language)
# ---------------------------------------------------------------------------

def _tests_maria():
    t1 = (
        '<interface name="LoginUI">\n'
        '  <data_model>\n'
        '    <data name="user" type="string" default="guest"/>\n'
        '    <data name="attempts" type="int" default="0"/>\n'
        '  </data_model>\n'
        '  <presentation>\n'
        '    <grouping id="form">\n'
        '      <input id="uid" bind="user"/>\n'
        '      <activator id="submit"><event type="click" action="login"/></activator>\n'
        '    </grouping>\n'
        '  </presentation>\n'
        '</interface>\n'
    )
    e1 = (
        '{"data_model": [{"default": "0", "name": "attempts", "type": "int"}, '
        '{"default": "guest", "name": "user", "type": "string"}], '
        '"events": [{"action": "login", "on": "click", "source": "submit"}], '
        '"interactors": [{"bind": "user", "id": "uid", "kind": "input"}, '
        '{"id": "submit", "kind": "activator"}], '
        '"interface": "LoginUI"}\n'
    )

    t2 = (
        '<interface name="MenuUI">\n'
        '  <composition>\n'
        '    <selection id="theme"><property name="mode" value="dark"/></selection>\n'
        '    <output id="status"><property name="text" value="ready"/></output>\n'
        '  </composition>\n'
        '</interface>\n'
    )
    e2 = (
        '{"data_model": [], "events": [], '
        '"interactors": [{"id": "theme", "kind": "selection", "props": {"mode": "dark"}}, '
        '{"id": "status", "kind": "output", "props": {"text": "ready"}}], '
        '"interface": "MenuUI"}\n'
    )

    t3 = (
        '<interface name="NavUI">\n'
        '  <navigator id="home"><event on="select" action="go_home"/></navigator>\n'
        '</interface>\n'
    )
    e3 = (
        '{"data_model": [], "events": [{"action": "go_home", "on": "select", "source": "home"}], '
        '"interactors": [{"id": "home", "kind": "navigator"}], "interface": "NavUI"}\n'
    )

    raw4 = f'<tag>&"ok"\r\n{MARKER}end'
    t4 = emit_maria(raw4).replace(MARKER, 'TBL_OK')
    e4 = '<tag>&"ok"\r\nTBL_OKend'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_jevko():
    t1 = (
        'first name [John]\n'
        'last name [Smith]\n'
        'address [\n'
        '  city [New York]\n'
        '  zip [10021]\n'
        ']\n'
    )
    e1 = '{"address": {"city": "New York", "zip": "10021"}, "first name": "John", "last name": "Smith"}\n'

    t2 = (
        '@query address/city\n'
        'user [Ada] address [city [London] code [SW1]]\n'
    )
    e2 = '["London"]\n'

    t3 = (
        '@normalize\n'
        'expr[`[a + b`]]note[ok ``1]\n'
    )
    e3 = 'expr[`[a + b`]]note[ok ``1]\n'

    raw4 = f'a[b]`c]\n{MARKER}end'
    t4 = emit_jevko(raw4).replace(MARKER, 'TBL_OK')
    e4 = 'a[b]`c]\nTBL_OKend'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_hls():
    t1 = (
        '#EXTM3U\n'
        '#EXT-X-VERSION:3\n'
        '#EXT-X-TARGETDURATION:6\n'
        '#EXT-X-MEDIA-SEQUENCE:10\n'
        '#EXT-X-PLAYLIST-TYPE:VOD\n'
        '#EXTINF:4.5,Intro\n'
        'seg10.ts\n'
        '#EXTINF:5.5,Body\n'
        'seg11.ts\n'
        '#EXT-X-ENDLIST\n'
    )
    e1 = (
        '{"endlist": true, "kind": "media", "media_sequence": 10, "playlist_type": "VOD", '
        '"segment_count": 2, "segments": [{"duration": 4.5, "seq": 10, "title": "Intro", "uri": "seg10.ts"}, '
        '{"duration": 5.5, "seq": 11, "title": "Body", "uri": "seg11.ts"}], '
        '"target_duration": 6, "total_duration": 10.0, "version": 3}\n'
    )

    t2 = (
        '#EXTM3U\n'
        '#EXT-X-VERSION:4\n'
        '#EXT-X-STREAM-INF:BANDWIDTH=1280000,RESOLUTION=640x360,CODECS="avc1.4d401f"\n'
        'low/prog.m3u8\n'
        '#EXT-X-STREAM-INF:BANDWIDTH=2560000,RESOLUTION=1280x720,CODECS="avc1.4d401f"\n'
        'high/prog.m3u8\n'
    )
    e2 = (
        '{"kind": "master", "variants": ['
        '{"bandwidth": 1280000, "codecs": "avc1.4d401f", "resolution": "640x360", "uri": "low/prog.m3u8"}, '
        '{"bandwidth": 2560000, "codecs": "avc1.4d401f", "resolution": "1280x720", "uri": "high/prog.m3u8"}'
        '], "version": 4}\n'
    )

    t3 = (
        '#EXTM3U\n'
        '#EXT-X-VERSION:4\n'
        '#EXT-X-TARGETDURATION:4\n'
        '#EXT-X-BYTERANGE:1024@0\n'
        '#EXTINF:3.0,\n'
        'main.mp4\n'
    )
    e3 = (
        '{"endlist": false, "kind": "media", "media_sequence": 0, "playlist_type": null, '
        '"segment_count": 1, "segments": [{"byterange": "1024@0", "duration": 3.0, "seq": 0, "uri": "main.mp4"}], '
        '"target_duration": 4, "total_duration": 3.0, "version": 4}\n'
    )

    raw4 = f'#hls\n"ok"{MARKER}tail'
    t4 = emit_hls(raw4).replace(MARKER, '<TBL>')
    e4 = '#hls\n"ok"<TBL>tail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_fen():
    t1 = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1\n'
    e1 = (
        '{"active": "w", "castling": "KQkq", '
        '"counts": {"B": 2, "K": 1, "N": 2, "P": 8, "Q": 1, "R": 2, "b": 2, "k": 1, "n": 2, "p": 8, "q": 1, "r": 2}, '
        '"ep": "-", "fullmove": 1, "halfmove": 0, "material_balance": 0, "pieces": 32}\n'
    )

    t2 = '4k3/8/8/4P3/8/8/8/4K2R b K e3 3 24\n'
    e2 = (
        '{"active": "b", "castling": "K", '
        '"counts": {"K": 1, "P": 1, "R": 1, "k": 1}, '
        '"ep": "e3", "fullmove": 24, "halfmove": 3, "material_balance": 6, "pieces": 4}\n'
    )

    t3 = 'r3k2r/8/8/8/8/8/8/R3K3 w Qkq - 12 40\n'
    e3 = (
        '{"active": "w", "castling": "Qkq", '
        '"counts": {"K": 1, "R": 1, "k": 1, "r": 2}, '
        '"ep": "-", "fullmove": 40, "halfmove": 12, "material_balance": -5, "pieces": 5}\n'
    )

    raw4 = f'fen\n"1"{MARKER}end'
    t4 = emit_fen(raw4).replace(MARKER, '<TBL>')
    e4 = 'fen\n"1"<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_axt():
    t1 = (
        '# sample pairwise alignment\n'
        '0 chr19 3001012 3001019 chr11 70568380 70568387 - 3500\n'
        'TCAGCTCA\n'
        'TCAGTT-A\n'
    )
    e1 = (
        '{"blocks": [{"aligning": "chr11:70568380-70568387(-)", "gaps": 1, "id": 0, '
        '"identity": 0.75, "length": 8, "matches": 6, "mismatches": 1, '
        '"primary": "chr19:3001012-3001019", "score": 3500}]}\n'
    )

    t2 = (
        '1 chr1 100 105 chr2 200 205 + 500\n'
        'ACGTAC\n'
        'ACGTAC\n'
    )
    e2 = (
        '{"blocks": [{"aligning": "chr2:200-205(+)", "gaps": 0, "id": 1, '
        '"identity": 1.0, "length": 6, "matches": 6, "mismatches": 0, '
        '"primary": "chr1:100-105", "score": 500}]}\n'
    )

    t3 = (
        '0 hg38 1 4 mm10 10 13 + 120\n'
        'AAAA\n'
        'AAAT\n\n'
        '1 hg38 20 23 mm10 30 33 - 90\n'
        'CC-G\n'
        'CCGG\n'
    )
    e3 = (
        '{"blocks": ['
        '{"aligning": "mm10:10-13(+)", "gaps": 0, "id": 0, "identity": 0.75, "length": 4, '
        '"matches": 3, "mismatches": 1, "primary": "hg38:1-4", "score": 120}, '
        '{"aligning": "mm10:30-33(-)", "gaps": 1, "id": 1, "identity": 0.75, "length": 4, '
        '"matches": 3, "mismatches": 0, "primary": "hg38:20-23", "score": 90}]}\n'
    )

    raw4 = f'axt\n"ok"{MARKER}tail'
    t4 = emit_axt(raw4).replace(MARKER, '<TBL>')
    e4 = 'axt\n"ok"<TBL>tail'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


def _tests_dylannet():
    t1 = (
        '#refasm mscorlib.dll\n'
        'import System\n'
        'namespace Demo\n'
        '  class public Program\n'
        '    method public static integer fact(var n as integer)\n'
        '      if n <= 1 then\n'
        '        return 1\n'
        '      else\n'
        '        return n * fact(n - 1)\n'
        '      end if\n'
        '    end method\n'
        '    method public static void main()\n'
        '      Console::WriteLine("fact5=" + fact(5))\n'
        '    end method\n'
        '  end class\n'
        'end namespace\n'
    )
    e1 = 'fact5=120\n'

    t2 = (
        'class public LoopSum\n'
        '  method public static void main()\n'
        '    var s as integer = 0\n'
        '    for i = 1 upto 5\n'
        '      if i % 2 = 1 then\n'
        '        s = s + i\n'
        '      end if\n'
        '    next\n'
        '    Console::WriteLine(s)\n'
        '  end method\n'
        'end class\n'
    )
    e2 = '9\n'

    t3 = (
        'class public WhileTest\n'
        '  method public static void main()\n'
        '    var x as integer = 20\n'
        '    while x > 5\n'
        '      x = x - 6\n'
        '    end while\n'
        '    if x < 0 then\n'
        '      Console::Write("neg")\n'
        '    elseif x = 2 then\n'
        '      Console::Write("two")\n'
        '    else\n'
        '      Console::Write("other")\n'
        '    end if\n'
        '  end method\n'
        'end class\n'
    )
    e3 = 'two'

    raw4 = f'dylannet\n"1"{MARKER}end'
    t4 = emit_dylannet(raw4).replace(MARKER, '<TBL>')
    e4 = 'dylannet\n"1"<TBL>end'
    return [(t1, e1), (t2, e2), (t3, e3), (t4, e4)]


_SPECS = [
    ('maria67007', _tests_maria, 'https://en.wikipedia.org/wiki/MARIA_XML'),
    ('jevko67007', _tests_jevko, 'https://jevko.org/'),
    ('hls67007', _tests_hls, 'https://datatracker.ietf.org/doc/html/rfc8216'),
    ('fen67007', _tests_fen, 'https://github.com/antlr/grammars-v4/tree/master/fen'),
    ('axt67007', _tests_axt, 'https://github.com/lastz/lastz/blob/a93880f640776e9c7427326f1401a429ad14f2fb/src/axt.c'),
    ('dylannet67007', _tests_dylannet, 'https://rosettacode.org/wiki/Category:Dylan.NET'),
]


def register(reg):
    for k, mk_tests, ref in _SPECS:
        reg(k, 'python', ['-B', '/tools/exp67007a.py', k], mk_tests(), ref)


def js_wrap(t):
    pre, post = _split_raw(t)
    out = (
        f'const a = {json.dumps(pre, ensure_ascii=True)};\n'
        f'const m = "{MARKER}";\n'
        f'const b = {json.dumps(post, ensure_ascii=True)};\n'
        'std.out.puts(a + m + b);\n'
    )
    return _src(out, t, 'js')


def py_wrap(t):
    pre, post = _split_raw(t)
    out = (
        'import sys\n'
        f'a = {json.dumps(pre, ensure_ascii=True)}\n'
        f'm = "{MARKER}"\n'
        f'b = {json.dumps(post, ensure_ascii=True)}\n'
        'sys.stdout.write(a + m + b)\n'
    )
    return _src(out, t, 'py')
