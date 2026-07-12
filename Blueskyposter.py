#!/usr/bin/env python3

import os
import random
from io import BytesIO
from atproto import Client
import xcolourize
import time
import httpx
from atproto_client.exceptions import InvokeTimeoutError
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent

tokenlist = []
with open(PROJECT_ROOT / "token.txt","rt") as myfile:
    for line in myfile:
        tokenlist.append(line)

BLUESKY_HANDLE = str(tokenlist[0])[:-1]
BLUESKY_PASSWORD = tokenlist[1]


RESOLUTIONS = [
    (360, 640),
    (640, 1136),
    (820, 1180),
    (1080, 1920),
    (1440, 2560),
    (800, 600),
    (1024, 768),
    (1280, 800),
    (1366, 768),
    (1920, 1080),
    (2560, 1440),
    (3440, 1440),
    (3840, 2160),
]

#def random_hex():
#    return ''.join(random.choice("0123456789abcdef") for _ in range(6) )
#
#def random_colours():
#    colour0 = random_hex()
#    colour1 = random_hex()
#    while colour0 == colour1:
#        colour1 = random_hex()
#    return colour0, colour1

# There is no reason for these to be 16, except that I think they're neat.

COLOURS = [
["1a1c2c","5d275d","b13e53","ef7d57","ffcd75","a7f070","38b764","257179","29366f","3b5dc9","41a6f6","73eff7","f4f4f4","94b0c2","566c86","333c57",],
["000000","1d2b53","7e2553","008751","ab5236","5f574f","c2c3c7","fff1e8","ff004d","ffa300","ffec27","00e436","29adff","83769c","ff77a8","ffccaa",],
["d1b187","c77b58","ae5d40","79444a","4b3d44","ba9158","927441","4d4539","77743b","b3a555","d2c9a5","8caba1","4b726e","574852","847875","ab9b8e",],
["ffffff","6df7c1","11adc1","606c81","393457","1e8875","5bb361","a1e55a","f7e476","f99252","cb4d68","6a3771","c92464","f48cb6","f7b69e","9b9c82",],
["213b25","3a604a","4f7754","a19f7c","77744f","775c4f","603b3a","3b2137","170e19","2f213b","433a60","4f5277","65738c","7c94a1","a0b9ba","c0d1cc",],
["28282e","6c5671","d9c8bf","f98284","b0a9e4","accce4","b3e3da","feaae4","87a889","b0eb93","e9f59d","ffe6c6","dea38b","ffc384","fff7a0","fff7e4",],
["e4a672","b86f50","743f39","3f2832","9e2835","e53b44","fb922b","ffe762","63c64d","327345","193d3f","4f6781","afbfd2","ffffff","2ce8f4","0484d1",],
["16171a","7f0622","d62411","ff8426","ffd100","fafdff","ff80a4","ff2674","94216a","430067","234975","68aed4","bfff3c","10d275","007899","002859",],
["000000","626262","898989","adadad","ffffff","9f4e44","cb7e75","6d5412","a1683c","c9d487","9ae29b","5cab5e","6abfc6","887ecb","50459b","a057a3",],
["140c1c","442434","30346d","4e4a4e","854c30","346524","d04648","757161","597dce","d27d2c","8595a1","6daa2c","d2aa99","6dc2ca","dad45e","deeed6",],
["ddcf99","cca87b","b97a60","9c524e","774251","4b3d44","4e5463","5b7d73","8e9f7d","645355","8c7c79","a99c8d","7d7b62","aaa25d","846d59","a88a5e",],
["000000","181818","282828","383838","474747","565656","646464","717171","7e7e7e","8c8c8c","9b9b9b","ababab","bdbdbd","d1d1d1","e7e7e7","ffffff",],
["000000","001418","002024","002c38","143444","443444","583c48","6c4c44","806058","6c706c","888078","a49484","c4ac9c","d8b0a8","ecd4d0","fcfcfc",],
["313432","323e42","454b4b","3a5f3b","7c4545","675239","625055","516b43","796c64","718245","9e805c","998579","ac9086","a6a296","b4ab8f","bcb7a5",],
["000000","555555","aaaaaa","ffffff","0000aa","5555ff","00aa00","55ff55","00aaaa","55ffff","aa0000","ff5555","aa00aa","ff55ff","aa5500","ffff55",],
["699fad","3a708e","2b454f","111215","151d1a","1d3230","314e3f","4f5d42","9a9f87","ede6cb","f5d893","e8b26f","b6834c","704d2b","40231e","151015",],
["4d004c","8f0076","c70083","f50078","ff4764","ff9393","ffd5cc","fff3f0","000221","000769","00228f","0050c7","008bf5","00bbff","47edff","93fff8",],
["c09dc3","ebaebc","ffcabb","ffe5ba","c8dcbe","a0cac2","87afbb","9dccd7","c3deeb","a6c7e7","97abd4","8b8fb0","b5a5d3","e1b6db","ffcbd7","ffe8dc","f4d2cd","e2b7be","c19caf","7d7390","ada3b9","cbbfcf","e5d9e1","fff7f0",],
]

def random_colours():
    palette = random.choice(COLOURS)
    colour0, colour1 = random.sample(palette, 2)
    return colour0, colour1

def generate_random_wallpaper():
    width, height = random.choice(RESOLUTIONS)
    colour0, colour1 = random_colours()
    mode = random.choice(xcolourize.MODES)
    emblem = random.choice(xcolourize.EMBLEMS)
    image = xcolourize.generateimagesaveless(
        colour0=colour0,
        colour1=colour1,
        mode=mode,
        emblem=emblem,
        width=width,
        height=height,
    )

    caption = (
        f"#{colour0}-"
        f"#{colour1} "
        f"{mode} and "
        f"{emblem} - "
        f"{width}x{height}"
    )
    return image, caption

def image_to_bytes(image):
    buffer = BytesIO()
    image.save(
        buffer,
        format="PNG"
    )
    return buffer.getvalue()

def post_to_bluesky(image, caption):
    while True:
        try:
            client = Client()
            client.login(
                BLUESKY_HANDLE,
                BLUESKY_PASSWORD
            )
            client.send_image(
                text=caption,
                image=image_to_bytes(image),
                image_alt=caption,
            )
            #print(f"Successfully posted to Bluesky at {datetime.now()}")
            return
        except (InvokeTimeoutError, httpx.ReadTimeout) as e:
            #print(f"Bluesky timed out ({e}). Retrying in 30 seconds...")
            time.sleep(30)
        except Exception:
            raise

def main():
    image, caption = generate_random_wallpaper()
    post_to_bluesky(image, caption)

if __name__ == "__main__":
    main()