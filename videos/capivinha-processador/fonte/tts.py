import ssl, asyncio, sys, edge_tts, edge_tts.communicate as c
c.SSL_CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
async def main(voice, text, out, rate="+0%", pitch="+0Hz"):
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(out)
asyncio.run(main(*sys.argv[1:]))
