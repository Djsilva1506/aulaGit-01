"""Gera as falas com vozes neurais e salva os tempos de cada palavra (vozes.json)."""
import asyncio, json, subprocess, os
import edge_tts
here = os.path.dirname(os.path.abspath(__file__))
FALAS = [
  ('n1', 'narrador', 'A mamãe foi cozinhar ovos pra Capivinha...'),
  ('m1', 'mae', 'Ih... o gás acabou!'),
  ('f1', 'filha', 'Mamãe, tô com fome...'),
  ('n2', 'narrador', 'Mas a mamãe achou na internet um cozedor de ovos elétrico... e comprou!'),
  ('m2', 'mae', 'Nossa! Além de ajudar, é muito barato!'),
  ('n3', 'narrador', 'Quer um cozedor de ovos igual ao da mamãe da Capivinha, pra não passar apuro quando o gás acaba? Clique no link da bio e confira!'),
]
VOZ = {
  'narrador': dict(voice='pt-BR-AntonioNeural', rate='+8%', pitch='+0Hz'),
  'mae': dict(voice='pt-BR-FranciscaNeural', rate='+4%', pitch='+0Hz'),
  'filha': dict(voice='pt-BR-ThalitaMultilingualNeural', rate='+0%', pitch='+40Hz'),
}
async def gera(nome, quem, texto):
    c = edge_tts.Communicate(texto, boundary='WordBoundary', **VOZ[quem])
    words, audio = [], bytearray()
    async for ch in c.stream():
        if ch['type'] == 'audio': audio += ch['data']
        elif ch['type'] == 'WordBoundary':
            words.append([ch['text'], ch['offset'] / 1e7, ch['duration'] / 1e7])
    mp3 = os.path.join(here, 'audio', nome + '.mp3'); open(mp3, 'wb').write(audio)
    wav = os.path.join(here, 'audio', nome + '.wav')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', wav], check=True)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav]))
    return dict(nome=nome, quem=quem, texto=texto, dur=d, words=words)
async def main():
    out = [await gera(*f) for f in FALAS]
    json.dump(out, open(os.path.join(here, 'vozes.json'), 'w'), ensure_ascii=False, indent=1)
    for o in out: print(o['nome'], round(o['dur'], 2), [(w[0], round(w[1], 2)) for w in o['words']])
asyncio.run(main())
