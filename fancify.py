import sys
import os
from PIL import Image, ImageDraw, ImageFont, ExifTags, ImageOps
from colorthief import ColorThief

MODE = 1

border_rat = 0.1
bold_rat   = 0.05
sub_rat    = 0.0275
cour_rat   = 0.02

ext_rat    = 2*border_rat + bold_rat + sub_rat

if len(sys.argv) < 2:
    print("No filename given?")
    exit(1)

fn, _ = os.path.splitext(sys.argv[1])

im = Image.open(sys.argv[1]).convert("RGB")
im = ImageOps.exif_transpose(im)
exif = im.getexif()

for ifd_id in ExifTags.IFD:
    # if ifd_id.name != "Exif":
    #     continue

    try:
        ifd = exif.get_ifd(ifd_id)
    except KeyError:
        continue

    for k,v in ifd.items():
        if k not in ExifTags.TAGS:
            continue
        print(k, ExifTags.TAGS[k], v)
        if ExifTags.TAGS[k] == "FocalLength":
            foc = f"{v}mm".strip()
        if ExifTags.TAGS[k] == "ApertureValue" or ExifTags.TAGS[k] == "FNumber":
            ape = f"f/{round(float(v), 2)}".strip()
        if ExifTags.TAGS[k] == "LensModel":
            lmd = v.rstrip("\0")
        if ExifTags.TAGS[k] == "ISOSpeedRatings":
            iso = f"ISO{v}"
        if ExifTags.TAGS[k] == "ExposureTime":
            den = int(1 / float(v))
            exp = f"1/{den}"
        if ExifTags.TAGS[k] == "DateTimeOriginal":
            (date, time) = v.split(" ")
            date = date.replace(":", ".")


for tid in exif:
    tag = ExifTags.TAGS.get(tid, tid)
    dat = exif.get(tid)

    if tag == "Model":
        mod = dat.strip()
        break

maxdim   = max(im.size[0], im.size[1])

border = int(maxdim * border_rat)
bold   = int(maxdim * bold_rat)
sub    = int(maxdim * sub_rat)
cour   = int(maxdim * cour_rat)

bold  = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", bold, index=1)
sub   = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", sub, index=7)
cour  = ImageFont.truetype("/System/Library/Fonts/Monaco.ttf", cour)

nim = None

if MODE==0:
    nx = im.size[0] + 2*border
    ny = im.size[1] + 3*border + int((bold_rat+sub_rat)*maxdim)

    nim = Image.new("RGB", (nx, ny), (0xff, 0xff, 0xff))
    nim.paste(im, (border, border))

    d = ImageDraw.Draw(nim)
    d.fontmode = "L"

    offy = border + im.size[1] + border - d.textbbox((0,0), "TEST", font=bold)[1]/2
    d.text((border, offy), mod, font=bold, fill=(0, 0, 0))

    offy += bold_rat * maxdim
    d.text((border, offy), lmd, font=sub, fill=(0xa0, 0xa0, 0xa0))

    rtxt = f"{iso} {foc} {ape} {exp}\n{time} {date}"
    offx = im.size[0] + border
    offy = border + im.size[1] + border + (bold_rat+sub_rat)*maxdim//2
    d.text((offx, offy), rtxt, font=cour, fill=(0xa0, 0xa0, 0xa0), anchor="rm", align="right", spacing=maxdim*cour_rat/3)

    nim.save("prettyimg.jpg")
elif MODE==1:
    sq = im.size[0]//6
    sqh = int(sq*2/3)

    nx = im.size[0] + 2*border
    ny = im.size[1] + int(3*border) + int((bold_rat+sub_rat)*maxdim) + sqh

    nim = Image.new("RGB", (nx, ny), (0xff, 0xff, 0xff))

    offy = border + int((bold_rat+sub_rat)*maxdim) + border//2
    nim.paste(im, (border, offy))

    d = ImageDraw.Draw(nim)
    d.fontmode = "L"

    offy = border - d.textbbox((0,0), "TEST", font=bold)[1]//2
    d.text((border, offy), mod, font=bold, fill=(0, 0, 0))

    offy += bold_rat * maxdim
    d.text((border, offy), lmd, font=sub, fill=(0xa0, 0xa0, 0xa0))

    rtxt = f"{iso} {foc} {ape} {exp}\n{time} {date}"
    offx = im.size[0] + border
    offy = border + (bold_rat+sub_rat)*maxdim//2
    d.text((offx, offy), rtxt, font=cour, fill=(0xa0, 0xa0, 0xa0), anchor="rm", align="right", spacing=maxdim*cour_rat/3)

    ct = ColorThief(sys.argv[1])
    pal = ct.get_palette(color_count=6, quality=2)

    offy = border + int((bold_rat+sub_rat)*maxdim) + border//2 + im.size[1] + border//2
    for x in range(6):
        coords = (border+x*sq, offy, border+(x+1)*sq, offy+sqh)
        d.rectangle(coords, fill=pal[x])

# Save image
nim.save(fn+"_fancy_exif.jpg", quality=100, optimize=True, subsampling="4:4:4")
