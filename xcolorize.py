from PIL import Image, ImageOps, ImageFont, ImageDraw
import colornames
import random
import math
from itertools import combinations
import os

def foldermake(folder, x, y):
    try:
        os.makedirs("./Completed/"+ folder + "/#" + x + "/#" + y)
    except FileExistsError:
        print(f"Folder already exists")
    except PermissionError:
        print(f"Permission denied: Unable to create.")
    except Exception as e:
        print(f"An error occurred: {e}")

def createrandomimage():
    image = Image.new('RGB', (960, 540))
    for x in range(image.width):
        for y in range(image.height):
            muse = ((x+y/2)/700)-0.385
            weight = [1-muse, muse]
            image.putpixel((x, y), random.choices([(0, 0, 0), (255, 255, 255)], weights = weight, k=1)[0])
    image = image.resize((1920, 1080), resample=0)
    image.save('Templates/Random.png')

def createcolumnimage():
    image = Image.new('RGB', (960, 540))
    for x in range(image.width):
        ran = random.randint(0, 700)
        for y in range(image.height):
            if x >= (y/2)+ran:
                image.putpixel((x, y), (255,255,255))
            else:
                image.putpixel((x, y), (0,0,0))
    image = ImageOps.flip(image)
    image = image.resize((1920, 1080), resample=0)
    image.save('Templates/Column.png')

def createbarredimage():
    image = Image.new('RGB', (960, 540))
    for x in range(image.height):
        ran = random.randint(0, 700)
        for y in range(image.width):
            if y >= (x/2)+ran:
                image.putpixel((y, x), (255,255,255))
            else:
                image.putpixel((y, x), (0,0,0))
    image = ImageOps.flip(image)
    image = image.resize((1920, 1080), resample=0)
    image.save('Templates/Bars.png')

def createangledimage():
    image = Image.new('RGB', (960, 540))
    for x in range((image.height) - 1):
        for ran in [random.randint(0, image.height),random.randint(0, image.height) + 150,random.randint(0, image.height) + 300]:
            for y in range(image.width):
                if y == (x/2)+ran:
                    a = x
                    b = y
                    while b:
                        try:
                            image.putpixel((b, a), (255,255,255))
                            image.putpixel((b, a+1), (255,255,255))
                        except IndexError:
                            break
                        a = a - 2
                        b = b + 1
    image = image.resize((1920, 1080), resample=0)
    image.save('Templates/Angle.png')

def lum(x):
    colour = tuple(int(x[i:i+2], 16) for i in (0, 2, 4))
    return math.sqrt( .2126 * colour[0] + .7152 * colour[1] + .0722 * colour[2] )

def imagegen(x, mode):
    j = x.split(" ")
    emblem = Image.open("./Templates/Emblem.png").convert("L")
    mask = Image.open("./Templates/Emblem mask.png").convert("L")
    colour1 = tuple(int(j[0][i:i+2], 16) for i in (0, 2, 4))
    colour2 = tuple(int(j[1][i:i+2], 16) for i in (0, 2, 4))
    font = ImageFont.truetype("./Templates/monogram-extended.ttf", 32)
    if mode == "Narrow":
        oldimage = Image.open("./Templates/Narrow Final.png").convert("L")
    elif mode == "Wide":
        oldimage = Image.open("./Templates/Wide Final.png").convert("L")
    elif mode == "Narrowest":
        oldimage = Image.open("./Templates/Narrowest Final.png").convert("L")
    elif mode == "Widest":
        oldimage = Image.open("./Templates/Widest Final.png").convert("L")
    elif mode == "Random":
        createrandomimage()
        oldimage = Image.open("./Templates/Random.png").convert("L")
    elif mode == "Bars":
        createbarredimage()
        oldimage = Image.open("./Templates/Bars.png").convert("L")
    elif mode == "Column":
        createcolumnimage()
        oldimage = Image.open("./Templates/Column.png").convert("L")
    elif mode == "Angle":
        createangledimage()
        oldimage = Image.open("./Templates/Angle.png").convert("L")
    gray_image = Image.composite(emblem, oldimage, mask)
    draw = ImageDraw.Draw(gray_image)
    draw.text((760, 368),colornames.find(j[1]),(0),font=font)
    draw.text((760, 390),"#" + j[1].upper(),(0),font=font)
#   draw.text((760, 412),"RGB " + str(colour1)[1:-1].replace(',', '') ,(0),font=font)
    draw.text((1158, 710),colornames.find(j[0]),(255),font=font,anchor="rs")
    draw.text((1158, 688),"#" + j[0].upper(),(255),font=font,anchor="rs")
#   draw.text((1158, 666),"RGB " + str(colour2)[1:-1].replace(',', ''),(255),font=font,anchor="rs")
    colorized_image = ImageOps.colorize(gray_image, black=colour1, white=colour2)
    foldermake(mode, j[0], j[1])
    colorized_image.save("./Completed/" + mode + "/#" + j[0] + "/#" + j[1] + "/#" + j[0] + " - #" + j[1] + " " + mode +".png","PNG")

g = [
#place hexcodes without # symbol here
"272946",
"eda031",
"e7ffee",]
g.sort(key=lum)
h = [
#place two-colour hexcode combinations here. This is useful if you wanna create a specific combo in a specific orientation.
"998923 1243fe"
]
for j in combinations(g, 2):
    h.append(' '.join(j))
for i in h:
    for x in ["Narrow", "Random", "Wide", "Narrowest", "Widest", "Bars", "Column", "Angle", ]:
        imagegen(i, x)