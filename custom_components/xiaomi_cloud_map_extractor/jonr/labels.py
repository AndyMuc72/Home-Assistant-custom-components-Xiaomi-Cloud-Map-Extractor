"""Fit upright labels in actual room pixels, excluding robot and dock."""
from functools import lru_cache
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont


def rectangles(mask):
    # Histogram of uninterrupted vertical runs; split stacks at room boundaries.
    width, height = mask.size
    pixels = mask.tobytes()
    heights = [0] * width
    best = {}
    for y in range(height):
        stack = []
        prev = 0
        for x in range(width + 1):
            i = y * width + x
            rid = pixels[i] if x < width else 0
            if x < width:
                heights[x] = heights[x] + 1 if y and pixels[i-width] == rid else 1
            h = heights[x] if rid else 0
            start = x
            while stack and (rid != prev or stack[-1][1] > h):
                start, rows = stack.pop()
                w = x - start
                score = min(w, 6*rows) * min(rows, w/2)
                if score > best.get(prev, (0,))[0]:
                    best[prev] = (score, (start, y+1-rows, x, y+1))
            if 3 <= rid <= 63 and (not stack or stack[-1][1] < h):
                stack.append((x if rid != prev else start, h))
            prev = rid
    return {rid: pair[1] for rid, pair in best.items()}


@lru_cache(maxsize=32)
def font(size):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def draw_limits(image, data):
    frame = getattr(data, "_jonr_zone_frame", None)
    if not frame or not getattr(data, "_jonr_limits", None):
        return
    left, top, width, height, rotation = frame

    def pixel(x, y):
        u, v = (x-left+0.5)/width, (y-top+0.5)/height
        a, b = [(u,v), (v,1-u), (1-u,1-v), (1-v,u)][int(rotation//90)]
        return round(a*image.width), round(b*image.height)

    layer = Image.new("RGBA", image.size)
    pen = ImageDraw.Draw(layer)
    for mode, points in data._jonr_limits:
        path = [pixel(x,y) for x,y in points]
        color = "#ffb320" if mode == "mop" else "#ff304d"
        if mode != "wall":
            if len(path) == 2:
                (x,y),(r,b) = path
                path = [(x,y),(r,y),(r,b),(x,b)]
            if mode == "vacuum":
                mask = Image.new("L", image.size)
                ImageDraw.Draw(mask).polygon(path, fill=255)
                hatch = Image.new("RGBA", image.size, color+"16")
                stripes = ImageDraw.Draw(hatch)
                for x in range(0, image.width+image.height, max(5, image.width//55)):
                    stripes.line((x, 0, x-image.height, image.height), fill=color+"69",
                                 width=max(1, image.width//450))
                layer.paste(hatch, (0, 0), mask)
                color += "bf"
            else:
                pen.polygon(path, fill=color+"45")
            path.append(path[0])
        stroke = max(1, image.width//320) if mode == "vacuum" else max(2, image.width//200)
        pen.line(path, fill=color, width=stroke)
    image.paste(layer.convert("RGB"), (0,0), layer.getchannel("A"))


def annotate(data, options, names, cleaning, docked=False):
    image = data.image.data.copy()
    mask = data._jonr_mask
    for rid, color in options.get("room_colors", {}).items():
        # Blend on the display copy only, preserving traces and protected icons.
        alpha = mask.convert("L").point(lambda p: 165 if p == rid else 0)
        image.paste(color, (0, 0, *image.size), alpha.resize(image.size, Image.Resampling.NEAREST))
    pen = ImageDraw.Draw(image)
    fallback = getattr(data, "_jonr_positions", {})
    dock = fallback.get("_dock_anchor") or getattr(data, "_dock_anchor", None)
    robot = fallback.get("_robot_anchor") or getattr(data, "_robot_anchor", None)
    data._jonr_dock_point = (
        [50 + 100 * dock[0] / image.width, 50 + 100 * dock[1] / image.height] if dock else None
    )
    if fallback.get("_dock_anchor"):
        dx, dy, r, _ = dock
        u, v = round(image.width/2+dx), round(image.height/2+dy)
        pen.ellipse((u-r,v-r,u+r,v+r), fill="#425565", outline="white")
        pen.polygon([(u+r*x,v+r*y) for x,y in
                     [(0.2,-.75),(-.48,.08),(-.05,.08),(-.2,.75),(.48,-.1),(.05,-.1)]], fill="white")
    at_station = docked and dock
    data._jonr_robot_point = (
        [50 + 100 * robot[0] / image.width, 50 + 100 * robot[1] / image.height]
        if not at_station and robot and fallback.get("vacuum_position_source") == "map" else None
    )
    if not at_station and robot:
        import math
        dx, dy, r, angle = robot
        u, v = round(image.width/2+dx), round(image.height/2+dy)
        fill = "#607788" if fallback.get("_robot_anchor") else "#102535"
        pen.ellipse((u-r,v-r,u+r,v+r), fill=fill, outline="white", width=max(1,r//5))
        u += round(.46*r*math.cos(angle))
        v += round(.46*r*math.sin(angle))
        dot = max(1, r//3)
        pen.ellipse((u-dot,v-dot,u+dot,v+dot), fill="white")
    elif at_station:
        dx, dy, dock_radius, radius = dock
        x, y = round(image.width/2+dx), round(image.height/2+dy)
        gap = dock_radius + radius - max(1, min(dock_radius, radius)//4)
        for u, v in ((x,y+gap), (x,y-gap), (x+gap,y), (x-gap,y)):
            if radius <= u < image.width-radius and radius <= v < image.height-radius:
                box = (u-radius, v-radius, u+radius, v+radius)
                pen.ellipse(box, fill="#172831", outline="white", width=max(1, radius//5))
                dot = max(1, radius//3)
                pen.ellipse((u-dot,v-dot,u+dot,v+dot), fill="white")
                mask = mask.copy()
                ImageDraw.Draw(mask).rectangle(
                    (int((u-radius)*mask.width/image.width), int((v-radius)*mask.height/image.height),
                     int((u+radius)*mask.width/image.width), int((v+radius)*mask.height/image.height)), fill=0)
                break
    room_mask = getattr(data, "_jonr_room_mask", data._jonr_mask)
    data._jonr_points = {
        str(k): [round(50*(l+r)/room_mask.width, 2), round(50*(t+b)/room_mask.height, 2)]
        for k, (l,t,r,b) in rectangles(room_mask).items()
    }
    clean = BytesIO()
    image.save(clean, format="PNG")
    data._jonr_clean_png = clean.getvalue()
    # The interactive card draws restrictions separately from the editable base.
    if getattr(data, "_jonr_limits", None):
        draw_limits(image, data)
        output = BytesIO()
        image.save(output, format="PNG")
        data._jonr_restricted_png = output.getvalue()
    if options.get("enabled", True) and not options.get("interactive"):
        boxes = rectangles(mask)
        sx, sy = image.width / mask.width, image.height / mask.height
        params = data.additional_parameters
        current = params.get("jonr_room") if cleaning and options.get("highlight_current_room", True) else None
        for rid, (l, t, r, b) in boxes.items():
            name = names.get(rid) or params["jonr_rooms"].get(str(rid), "")
            if name == str(rid) or not options.get("show_name", True):
                name = ""
            number = str(rid) if options.get("show_id", True) else ""
            if not number and not options.get("show_name", True):
                continue
            text = f"{number} {name}".strip() or str(rid)
            x, y = round((l+r)*sx/2), round((t+b)*sy/2)
            limit = min(96, round(options.get("font_size", 9) * max(1, image.width/430)))
            for label in dict.fromkeys([text, number or text]):
                for size in range(limit, max(6, limit//2)-1, -1):
                    face = font(size)
                    a, c, d, e = pen.textbbox((0, 0), label, font=face)
                    w, h = (d-a+1)//2+3, (e-c+1)//2+2
                    if 2*w+2 <= (r-l)*sx and 2*h+2 <= (b-t)*sy:
                        pen.rounded_rectangle((x-w,y-h,x+w,y+h), radius=3,
                                              fill=options.get("highlight_color", "#ffdb58") if rid == current
                                              else options.get("background_color", "#f7fbff"))
                        pen.text((x-(a+d)//2,y-(c+e)//2), label, font=face,
                                 fill=options.get("color", "#102535"))
                        break
                else:
                    continue
                break
    else:
        return getattr(data, "_jonr_restricted_png", data._jonr_clean_png)
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()
