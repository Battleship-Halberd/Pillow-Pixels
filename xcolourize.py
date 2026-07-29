#!/usr/bin/env python3
# *-* coding: utf-8 *-*
"""
    xcolorize.py - This script is used to generate wallpapers with different colour schemes.
    Copyright (C) 2025 by ya boi, modified from code kindly improved and streamlined by Anonymous.

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""
from itertools import combinations
from datetime import timedelta
from pathlib import Path
import random
import math
import concurrent.futures
import argparse
import time
import os
import numpy as np
import colornames
from PIL import Image, ImageOps, ImageFont, ImageDraw

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "Templates" 
BACKGROUND_DIR = DATA_DIR / "Background"
EMBLEM_DIR = DATA_DIR / "Emblem"
FONTS_DIR = DATA_DIR / "Fonts"

PAIRS = []
# "", []
FINISHEDFOLDER, SINGLETONS = "Test", []
TARGETSIZE = "2560x1440"
DETERMINISTIC =  [
    "Ocean",
    "Diamonds",
    "Smudge",
    "Starry",
    "Horizontals5x3",
    "Verticals5x3",
    "Inca8x8",
    "Incalt8x8",
    "Bayer4x4",
    "Bayer16x16",
    "ClusterDot4x4",
    "ClusterDot8x8",
    "DiagDots8x8",
    "DiagDots16x16",
]
NONDETERMINISTIC =[
   "Angle",
    "Invert",
    "Bars",
    "Column",
    "Random",
    "RandomSmudge"
]
MODES = DETERMINISTIC + NONDETERMINISTIC
EMBLEMS = [
    "Alt",
    "Black",
    "Invert",
    "Normal",
    "White",
]

WHITESTLAST = "store_true"

 # 3 down, 2 across from the first pixel of the opposite colour is where the text should start. 
FONT, FONT_OFFSETS = ImageFont.truetype(FONTS_DIR / "earthbound-dialogue-gold.ttf", 11), [5,3,2,4]
#FONT2, FONT_OFFSETS2 = ImageFont.truetype(FONTS_DIR / "monogram-extended.ttf", 16),     [,3,2,4] # Monospace font for hexcode and RGB display.
FONT2, FONT_OFFSETS2 = ImageFont.truetype(FONTS_DIR / "RosesareFF0000.ttf", 8),          [5,6,3,5] #Font used in original web service-style pape. You can swap it out if you like.

def hex2rgb(hex0):

    if len(hex0) != 6:
        raise ValueError("Hex colour should be 6 characters long without a # symbol")
    try:
        return tuple(int(hex0[i:i+2], 16) for i in (0, 2, 4))
    except ValueError:
        raise ValueError("Hex colour must be a valid hex colour")

def get2sizes(dimensions):

    width,height = dimensions.split("x")
    try:
        width = int(width)
        height = int(height)
    except ValueError:
        raise ValueError("Dimensions must be in the form NUMBERxNUMBER")

    if width > 4000 or height  > 1800:
        emblemsize = 4
    elif width > 1300 or height > 900:
        emblemsize = 2
    else:
        emblemsize = 1
    return width, height, emblemsize

def getluminence(hex0):
    r, g, b = hex2rgb(hex0)
    return math.sqrt(.2126 * r + .7152 * g + .0722 * b)

def isvalidcolour(hex0):
    return len(hex0) == 6 and all(c in "0123456789abcdef" for c in hex0.lower())

def openemblem(emblemsetting, colour0, colour1, emblemsize):
    emblem = Image.open(EMBLEM_DIR / f"{emblemsetting}.png").convert("L") #TODO: Generate these templates with maths.
    if emblemsetting != "Mask":
        draw = ImageDraw.Draw(emblem)
        draw.text((FONT_OFFSETS[0],  FONT_OFFSETS[1]),colornames.find(colour1),(0),font=FONT)
        draw.text((FONT_OFFSETS2[0],  FONT_OFFSETS2[1] + 12),"#" + colour1.upper(),(0),font=FONT2)
        #draw.text((FONT_OFFSETS2[0],  FONT_OFFSETS2[1] + 20),"RGB " + str(hex2rgb(colour1))[1:-1].replace(', ', ' ') ,(0),font=FONT2)
        #draw.text((emblem.size[0] -FONT_OFFSETS2[2], emblem.size[1]- FONT_OFFSETS2[3] - 16),"RGB " + str(hex2rgb(colour0))[1:-1].replace(',', ''),(255),font=FONT2,anchor="rs")
        draw.text((emblem.size[0] -FONT_OFFSETS2[2], emblem.size[1]- FONT_OFFSETS2[3] - 8),"#" + colour0.upper(),(255),font=FONT2,anchor="rs")
        draw.text((emblem.size[0] -FONT_OFFSETS[2], emblem.size[1]- FONT_OFFSETS[3]),colornames.find(colour0),(255),font=FONT,anchor="rs")
    emblem1 = emblem.resize( (emblem.width * int(emblemsize), emblem.height * int(emblemsize)),resample=0)
    return emblem1

def makefolder(hex0, hex1, mode, emblem, finishedfolder):
    folder_path = (Path(finishedfolder) / f"#{hex0}" / f"#{hex1}" / f"{mode} and {emblem}")
    try:
        folder_path.mkdir(parents=True, exist_ok=True)
    except PermissionError as permission_error:
        print("Permission denied: Unable to create folder: " + str(permission_error))
    except OSError as os_error:
        print("An OS error occurred: " + str(os_error))
    else:
        return folder_path

def getfromamatrix_fast(image_arr, matrix):
    h, w = image_arr.shape[:2]
    matrix = np.array(matrix)
    rows, cols = matrix.shape
    lengthofmatrix = matrix.size - 1
    denom = w - h // 2
    offset = (h // 2) / denom
    x = np.arange(w, dtype=np.float32)[None, :]
    y = np.arange(h, dtype=np.float32)[:, None]
    coords = ((x + y / 2) / denom) - offset
    x_mod = x % cols
    y_mod = y % rows
    threshold = matrix[y_mod, x_mod] / lengthofmatrix
    mask = coords > threshold
    image_arr[mask] = 255
    return image_arr

def createdeterministicimage(mode, width, height):
    if width > 1300 or height > 900:
        w, h = width // 2, height // 2
    else:
        w, h = width, height
    image = np.zeros((h, w), dtype=np.uint8)
    denom = w - h // 2
    if denom == 0:
        raise ValueError("Invalid dimensions: width - height//2 must not be 0")
    x = np.arange(w, dtype=np.float32)[None, :]
    y = np.arange(h, dtype=np.float32)[:, None]
    muse = ((x + y / 2) / denom) - ((h // 2) / denom)

    if mode == "Diamonds":
        matrix = np.array([
            [0,32, 8,40, 2,34,10,42],
            [48,16,56,24,50,18,58,26],
            [12,44, 4,36,14,46, 6,38],
            [60,28,52,20,62,30,54,22],
            [3,35,11,43,1,33,9,41],
            [51,19,59,27,49,17,57,25],
            [15,47, 7,39,13,45, 5,37],
            [61,31,55,23,61,29,53,21],
        ])

        rows, cols = matrix.shape
        length = matrix.size - 1

        x_mod = np.arange(w)[None, :] % cols
        y_mod = np.arange(h)[:, None] % rows

        coords = muse
        threshold = matrix[y_mod, x_mod] / length

        image[coords > threshold] = 255
    elif mode in {
        "Starry", "Inca8x8", "Incalt8x8",
        "Verticals5x3", "Horizontals5x3",
        "Bayer4x4", "ClusterDot4x4", "ClusterDot8x8",
        "DiagDots8x8", "Bayer16x16", "DiagDots16x16"
    }:
        matrices = {
            "Starry": [
            [38, 0,55,17,46, 8,63,25,],
            [ 2,52, 3,53,10,60,11,61,],
            [43, 1,54,28,35, 9,62,20,],
            [23,41,30,32,31,33,22,40,],
            [42,12,59,29,34, 4,51,21,],
            [14,56,15,57, 6,48, 7,49,],
            [39,13,58,16,47, 5,50,24,],
            [27,37,18,44,19,45,26,36,],
            ],
            "Inca8x8": [
            [18,31, 5,40,52,44,10,33,],
            [35, 9,51,56,13,62,49, 6,],
            [ 2,46,60,21,26,23,58,43,],
            [39,54,16,28,12,29,15,55,],
            [ 0,42,59,24,27,22,61,47,],
            [34, 4,48,63,14,57,50,11,],
            [17,32, 8,45,53,41, 7,30,],
            [25,20,37, 1,38, 3,36,19,],
            ],
            "Incalt8x8": [
            [45,32,58,23,11,19,53,30,],
            [28,54,12, 7,50, 1,14,57,],
            [61,17, 3,42,37,40, 5,20,],
            [24, 9,47,35,51,34,48, 8,],
            [63,21, 4,39,36,41, 2,16,],
            [29,59,15, 0,49, 6,13,52,],
            [46,31,55,18,10,22,56,33,],
            [38,43,26,62,25,60,27,44,],
            ],
            "Verticals5x3": [
            [ 6,12, 0, 9, 3],
            [ 8,14, 2,11, 5],
            [ 7,13, 1,10, 4],
            ],
            "Horizontals5x3": [
            [ 3, 5, 4],
            [ 9,11,10],
            [ 0, 2, 1],
            [12,14,13],
            [ 6, 8, 7],
            ],
            "Bayer4x4": [
            [ 0, 8, 2, 10],
            [12, 4, 14, 6],
            [ 3, 11, 1, 9],
            [15, 7, 13, 5],
            ],
            "ClusterDot4x4": [
            [12, 5, 6,13],
            [ 4, 0, 1, 7],
            [11, 3, 2, 8],
            [15,10, 9,14],
            ],
            "ClusterDot8x8": [
            [24,12,16,28,39,51,47,35],
            [ 8, 0, 4,20,55,63,59,43],
            [10, 2, 6,22,53,61,57,41],
            [26,14,18,30,37,49,45,33],
            [40,52,48,36,25,13,17,29],
            [56,65,60,44, 9, 1, 5,21],
            [54,62,58,42,11, 3, 7,23],
            [38,50,46,34,27,15,19,31],
            ],
            "DiagDots8x8": [
            [24, 10, 12, 26, 35, 47, 49, 37],
            [ 8,  0,  2, 14, 45, 59, 61, 51],
            [22,  6,  4, 16, 43, 57, 63, 53],
            [30, 20, 18, 28, 33, 41, 55, 39],
            [34, 46, 48, 36, 25, 11, 13, 27],
            [44, 58, 60, 50,  9,  1,  3, 15],
            [42, 56, 62, 52, 23,  7,  5, 17],
            [32, 40, 54, 38, 31, 21, 19, 29],
            ],
            "Bayer16x16": [
            [  0,128, 32,160,  8,136, 40,168,  2,130, 34,162, 10,138, 42,170],
            [192, 64,224, 96,200, 72,232,104,194, 66,226, 98,202, 74,234,106],
            [ 48,176, 16,144, 56,184, 24,152, 50,178, 18,146, 58,186, 26,154],
            [240,112,208, 80,248,120,216, 88,242,114,210, 82,250,122,218, 90],
            [ 12,140, 44,172,  4,132, 36,164, 14,142, 46,174,  6,134, 38,166],
            [204, 76,236,108,196, 68,228,100,206, 78,238,110,198, 70,230,102],
            [ 60,188, 28,156, 52,180, 20,148, 62,190, 30,158, 54,182, 22,150],
            [252,124,220, 92,244,116,212, 84,254,126,222, 94,246,118,214, 86],
            [  3,131, 35,163, 11,139, 43,171,  1,129, 33,161, 9, 137, 41,169],
            [195, 67,227, 99,203, 75,235,107,193, 65,225, 97,201, 73,233,105],
            [ 51,179, 19,147, 59,187, 27,155, 49,177, 17,145, 57,185, 25,153],
            [243,115,211, 83,251,123,219, 91,241,113,209, 81,249,121,217, 89],
            [ 15,143, 47,175,  7,135, 39,167, 13,141, 45,173,  5,133, 37,165],
            [207, 79,239,111,199, 71,231,103,205, 77,237,109,197, 69,229,101],
            [ 63,191, 31,159, 55,183, 23,151, 61,189, 29,157, 53,181, 21,149],
            [255,127,223, 95,247,119,215, 87,253,125,221, 93,245,117,213, 85],
            ],
            "DiagDots16x16": [
            [126,116,100, 80, 82,102,118,120,128,138,154,174,172,152,136,134],
            [114,66,  54, 36, 38, 56, 68,104,140,188,200,218,216,198,186,150],
            [98, 52,  26, 22, 24, 30, 58, 88,156,202,228,232,230,224,196,166],
            [78, 34,   8,  6,  4, 18, 40, 84,174,220,246,248,250,236,214,170],
            [76, 32,  10,  0,  2, 20, 42, 86,178,222,244,254,252,234,212,168],
            [96, 50,  16, 12, 14, 28, 60, 90,158,204,238,242,240,226,194,164],
            [112,64,  48, 46, 44, 62, 70,106,142,190,206,208,210,192,184,148],
            [124,110, 94, 74, 72, 92,108,122,130,144,160,180,182,162,146,132],
            [129,139,155,175,173,153,137,135,127,117,101, 81, 83,103,119,121],
            [141,189,201,219,217,199,187,151,115, 67, 55, 37, 39, 57, 69,105],
            [157,203,229,233,231,225,197,167, 99, 53, 27, 23, 25, 31, 59, 89],
            [175,221,247,249,251,237,215,171, 79, 35,  9,  7,  5, 19, 41, 85],
            [179,223,245,255,253,235,213,169, 77, 33, 11,  1,  3, 21, 43, 87],
            [159,205,239,243,241,227,195,165, 97, 51, 17, 13, 15, 29, 61, 91],
            [143,191,207,209,211,193,185,149,113, 65, 49, 47, 45, 63, 71,107],
            [131,145,161,181,183,163,147,133,125,111, 95, 75, 73, 93,109,123],
            ],
        }

        matrix = np.array(matrices[mode])
        rows, cols = matrix.shape
        length = matrix.size - 1
        x_mod = np.arange(w)[None, :] % cols
        y_mod = np.arange(h)[:, None] % rows
        coords = muse
        threshold = matrix[y_mod, x_mod] / length
        image[coords > threshold] = 255
    elif mode == "Ocean":
        img = Image.open(BACKGROUND_DIR / f"{mode}.png").convert("L")
        img = img.resize((w, h), resample=Image.NEAREST)
        image = np.array(img)
    elif mode == "Smudge":
        coords = ((np.arange(w)[None, :] + np.arange(h)[:, None] / 2) / denom) - (h // 2) / denom
        image = np.clip(coords * 255, 0, 255).astype(np.uint8)
    image[muse <= 0] = 0
    image[muse >= 1] = 255
    pil = Image.fromarray(image, mode="L")
    return pil.resize((int(width), int(height)), resample=Image.NEAREST)

def createnondeterministicimage(mode, width, height):
    if width > 1300 or height > 900:
        w, h = width // 2, height // 2
    else:
        w, h = width, height
    x_grid = np.arange(w, dtype=np.float32)[None, :]
    y_grid = np.arange(h, dtype=np.float32)[:, None]
    denom = w - (h // 2)
    if denom == 0:
        raise ValueError("Invalid dimensions: width - height//2 must not be 0")
    muse = (x_grid + y_grid / 2 - (h // 2)) / denom
    arr = None
    if mode == "Random":
        r = np.random.random((h, w))
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        arr[r < muse] = 255

    elif mode == "Column":
        shifts = np.random.randint(0, denom, size=(w, 1)).astype(np.float32)
        mask = x_grid >= (y_grid / 2) + shifts.T
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        arr[mask] = 255
        arr = np.flipud(arr)

    elif mode == "Bars":
        x = np.arange(h, dtype=np.float32)[:, None]
        y = np.arange(w, dtype=np.float32)[None, :]
        shifts = np.random.randint(0, denom, size=(h, 1)).astype(np.float32)
        mask = y >= (x / 2) + shifts
        arr = np.zeros((h, w, 3), dtype=np.uint8)
        arr[mask] = 255
        arr = np.flipud(arr)

    elif mode == "Angle":
        arr2 = np.zeros((h, w), dtype=np.uint8)
        for key in range(h + 2 * w - 1):
            x_min = max(0, (key - (h - 1) + 1) // 2)
            x_max = min(w - 1, key // 2)
            n = x_max - x_min + 1
            if n <= 0:
                continue
            k = random.randint(0, n - 1)
            xs = np.arange(x_min, x_max - k + 1)
            ys = key - 2 * xs
            arr2[ys, xs] = 255
        arr = np.repeat(arr2[:, :, None], 3, axis=2)

    elif mode == "Invert":
        arr2 = np.zeros((h, w), dtype=np.uint8)
        max_key = h + 2 * w - 2
        for key in range(max_key + 1):
            x_min = max(0, (key - (h - 1) + 1) // 2)
            x_max = min(w - 1, key // 2)
            n = x_max - x_min + 1
            if n <= 0:
                continue
            xs = np.arange(x_min, x_max + 1)
            ys = key - 2 * xs
            u = key / max_key
            mean = u * n
            std = 0.18 * n
            cutoff = int(np.random.normal(mean, std))
            cutoff = max(0, min(cutoff, n - 1))
            jitter = np.random.randint(-1, 2, size=n)
            mask = np.arange(n) >= cutoff + jitter
            arr2[ys[mask], xs[mask]] = 0
            arr2[ys[~mask], xs[~mask]] = 255
        arr = np.repeat(arr2[:, :, None], 3, axis=2)

    elif mode == "RandomSmudge":
        r = np.random.random((h, w))
        arr2 = np.full((h, w), 255, dtype=np.uint8)
        p_black = (1 - muse) / 1.5
        p_gray = (1.5 - muse) / 1.5
        gray = (muse * 255).astype(np.uint8)
        gray_mask = r < p_gray
        black_mask = r < p_black
        arr2[gray_mask] = gray[gray_mask]
        arr2[black_mask] = 0
        arr = np.repeat(arr2[:, :, None], 3, axis=2)

    else:
        raise ValueError(f"Unknown mode: {mode}")

    arr[muse <= 0] = 0
    arr[muse >= 1] = 255
    image = Image.fromarray(arr, mode="RGB")
    return image.resize((int(width), int(height)), resample=Image.NEAREST)

def attachemblem(oldimage, emblemsetting, colour0, colour1, emblemsize):
    emblem = openemblem(emblemsetting, colour0, colour1, emblemsize)
    mask = openemblem("Mask", "x", "x", emblemsize)
    secret1 = Image.new('L', oldimage.size, 0)
    secret2 = Image.new('L', oldimage.size, 0)
    offset = ((oldimage.size[0] - emblem.size[0]) // 2, (oldimage.size[1] - emblem.size[1]) // 2)
    secret1.paste(mask, offset)
    secret2.paste(emblem, offset)
    oldimage.paste(secret2, secret1)
    return oldimage

def generateimage(colour0, colour1, mode, emblem, finishedfolder, width, height, emblemsize, count, total,):
    smallstart = time.perf_counter()
    try:
        folderpath = makefolder(colour0, colour1, mode, emblem, finishedfolder)
        filename = f"#{colour0}-#{colour1} {mode} and {emblem} - {width}x{height}.png"
        if mode in NONDETERMINISTIC:
            oldimage = createnondeterministicimage(mode, width, height).convert("L")
        elif mode in DETERMINISTIC:
            oldimage = createdeterministicimage(mode, width, height).convert("L")
        else:
            print("worker malformed: " + filename)
        attachemblem(oldimage, emblem, colour0, colour1, emblemsize)
        ImageOps.colorize(oldimage, black=hex2rgb(colour0), white=hex2rgb(colour1)).save(folderpath / filename, "png")
    except Exception as general_error:
        print(f"Error creating image for {filename}: {type(general_error).__name__}: {general_error}")
    smallend = time.perf_counter()
    print(f"Currently {(count/total)*100:.2f}% completed. It took {(smallend-smallstart):.2f} seconds to generate image {format(count,',d')}/{format(total,',d')}: {colour0}-{colour1} {mode} and {emblem}          ", end = "\r")

def generateimagesaveless(
    colour0,
    colour1,
    mode,
    emblem,
    width,
    height,
    emblemsize=None,
):
    if emblemsize is None:
        _, _, emblemsize = get2sizes(f"{width}x{height}")

    if mode in NONDETERMINISTIC:
        img = createnondeterministicimage(
            mode,
            width,
            height
        ).convert("L")
    else:
        img = createdeterministicimage(
            mode,
            width,
            height
        ).convert("L")

    img = attachemblem(
        img,
        emblem,
        colour0,
        colour1,
        emblemsize
    )

    return ImageOps.colorize(
        img,
        black=hex2rgb(colour0),
        white=hex2rgb(colour1)
    )



def getcommandargs():

    parser = argparse.ArgumentParser(description="Generate simple wallpapers with different colour schemes.")

    parser.add_argument(
        "morecolours",
        type=str,
        nargs="*",
        help="The hex colours to generate the wallpapers for.",
        default=SINGLETONS
    )

    parser.add_argument(
        "--background", "-b",
        type=str,
        nargs="+",
        help="The modes to generate the wallpaper backgrounds.",
        choices=MODES,
        default=MODES
    )

    parser.add_argument(
        "--emblem", "-e",
        type=str,
        nargs="+",
        help="The emblems to generate on top .",
        choices=EMBLEMS,
        default=EMBLEMS
    )

    parser.add_argument(
         "--dimensions","-d",
        type=str,
        help="The dimensions of the target image. For example, 800x600",
        default=TARGETSIZE
    )

    parser.add_argument(
        "--finishedfolder", "-s",
        type=str,
        help="The folder to save wallpapers to.",
        default=FINISHEDFOLDER
    )

    parser.add_argument(
        "--whitestlast","-w",
        help="Set to generate images with the darker colour (as far as we can tell) first.",
        action=WHITESTLAST 
    )

    args = parser.parse_args()

    return args.__dict__

def main(morecolours, background, emblem, dimensions, finishedfolder,  whitestlast,):

    #Check that all passed values from the terminal are good values.
    if morecolours is not SINGLETONS:
        for x in morecolours:
            SINGLETONS.append(x)
    modes = background
    emblems = emblem
    finishedfolder = finishedfolder
    width, height, emblemsize = get2sizes(dimensions)

    if PAIRS == []:
        if not len(SINGLETONS) >= 2:
            raise ValueError("At least two colours are required")

    if not all(isvalidcolour(colour) for colour in SINGLETONS):
        raise ValueError("Colours must be valid hex colours")

    for pair in PAIRS:
        colours = pair.split("-")
        if not isvalidcolour(colours[0]):
            raise ValueError("Colours must be valid hex colours")
        if not isvalidcolour(colours[1]):
            raise ValueError("Colours must be valid hex colours")
    pairs = PAIRS
    #Create list of images to generate.
    SINGLETONS.sort(key=getluminence, reverse=whitestlast)
    for j in combinations(SINGLETONS, 2):
        pairs.append('-'.join(j))

    #Generate folders
    bigstart = time.perf_counter()
    print(f"Generating and caching folders at ./{finishedfolder}/...")
    for pair in pairs:
        colours = pair.split("-")
        with concurrent.futures.ThreadPoolExecutor() as thread_pool_executor:
            folder_futures = []
            for emblem in emblems:
                for mode in modes:
                    folder_future = thread_pool_executor.submit( makefolder, colours[0], colours[1], mode, emblem, finishedfolder)
                    folder_futures.append(folder_future)
    concurrent.futures.wait(folder_futures, return_when=concurrent.futures.ALL_COMPLETED)
    smallend = time.perf_counter()
    print("Folders generated!")
    print(f"Time taken to generate {format(len(pairs)*len(modes)*len(emblems),',d')} folders: {smallend - bigstart:.2f} seconds")

    #Generate images
    image_future = []
    total = len(modes)*len(pairs)*len(emblems)
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, int(os.cpu_count() * 0.75))) as process_pool_executor:
        for modescount, mode in enumerate(modes):
            for emblemscount, emblem in enumerate(emblems):
                for pairscount, pair in enumerate(pairs):
                    colours = pair.split("-")
                    processcount = (modescount)*len(emblems)*len(pairs) + (emblemscount)*len(pairs) + (pairscount)
                    image_future.append(process_pool_executor.submit(generateimage, colours[0], colours[1], mode, emblem, finishedfolder, width, height, emblemsize, processcount, total))
    concurrent.futures.wait(image_future, return_when=concurrent.futures.ALL_COMPLETED)
    bigend = time.perf_counter()
    print(f"\nAll images generated!")
    print(f"Generated {total} images. Total time {timedelta(seconds=(int(bigend - bigstart)))}") #

if __name__ == "__main__":
    main(**getcommandargs())