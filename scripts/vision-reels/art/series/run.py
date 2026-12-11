import sys
from concurrent.futures import ProcessPoolExecutor

from film import mix_audio, render

if __name__ == "__main__":
    ns = [int(s) for s in sys.argv[1:] if s.isdigit()]
    if "--proof" in sys.argv:
        for n in ns:
            render(n, True)
    else:
        with ProcessPoolExecutor(3) as pool:
            list(pool.map(mix_audio if "--audio" in sys.argv else render, ns))
