"""Quando cada fala começa (segundos). Gera falas.js para a animação."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
STARTS = {'n1': 0.3, 'f1': 2.6, 'm1': 3.9, 'n2': 8.0, 'm2': 19.6, 'n3': 23.6}
DUR = 30.5
if __name__ == '__main__':
    v = json.load(open(os.path.join(here, 'vozes.json')))
    out = []
    for f in v:
        toks = f['texto'].replace('...', '…').split()
        assert len(toks) == len(f['words']), f['nome']
        out.append(dict(nome=f['nome'], quem=f['quem'], start=STARTS[f['nome']], tokens=toks, words=f['words']))
    open(os.path.join(here, 'falas.js'), 'w').write('const FALAS = ' + json.dumps(out, ensure_ascii=False) + ';\nconst DUR = %s;\n' % DUR)
    print('ok')
