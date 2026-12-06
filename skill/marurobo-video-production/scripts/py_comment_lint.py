# Python の行の途中の説明（#）のあとに、処理らしきもの（; のあとに代入や呼び出し）が続いていないかを探す
import sys, io, tokenize, re
bad = 0
for p in sys.argv[1:]:
    try: toks = list(tokenize.generate_tokens(io.StringIO(open(p, encoding='utf-8').read()).readline))
    except Exception as e: print(p, 'tokenize error', e); continue
    # 18本目 4章：説明の中に「, "A"),」のような行の残り（かっこ・カンマ）が入って、行が文法の誤りになった（描く時まで気づかなかった）→ 文法も確かめる
    try:
        import ast; ast.parse(open(p, encoding='utf-8').read())
    except SyntaxError as e:
        print('%s:%s: 文法の誤り %s' % (p, e.lineno, e.msg)); bad += 1
    for t in toks:
        if t.type == tokenize.COMMENT and re.search(r'^#.*[、。）\w]\s*,\s*"[A-Z]"\),\s*$', t.string):
            print('%s:%d: 説明の中に行の残り（, "X"),）: %s' % (p, t.start[0], t.string[:120])); bad += 1
        if t.type == tokenize.COMMENT and re.search(r';\s*[A-Za-z_][\w\.\[\]\'"]*\s*(=|\.\w+\(|\()', t.string):
            print('%s:%d: %s' % (p, t.start[0], t.string[:120])); bad += 1
print('NG' if bad else 'OK', bad)
