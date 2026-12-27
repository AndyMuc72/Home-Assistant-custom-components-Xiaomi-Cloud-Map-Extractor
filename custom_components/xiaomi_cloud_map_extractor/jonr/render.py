"""JONR overlays, painted before the configured image rotation."""
import base64
import json
import math
import struct
from copy import copy

from PIL import Image, ImageDraw
from vacuum_map_parser_base.map_data import Path, Point
from vacuum_map_parser_base.config.size import Size
from vacuum_map_parser_base.config.color import SupportedColor


def trace(field, decompress):
    if not field:
        return None
    try:
        meta = json.loads(base64.b64decode(field))
        length = int(meta["lz4Len"])
        if not 0 < length <= 2_000_000 or length % 7:
            return None
        blob = decompress(base64.b64decode(meta["trace"]), length)
        paths = []
        previous = None
        for x, y, _, flags in struct.iter_unpack("<hhHB", blob):
            if flags & 128 or (flags & 7) >= 3:
                previous = None
                continue
            if previous != flags:
                paths.append([])
            previous = flags
            paths[-1].append(Point(y + 1, x))
        paths = [line for line in paths if len(line) > 1]
        if paths:
            return Path(sum(map(len, paths)), 7, None, paths)
    except (ValueError, KeyError, TypeError, IndexError, struct.error, OverflowError, RuntimeError):
        pass
    return None


def draw(generator, data, grid, width, height):
    # Keep the original generator and physical coordinates immutable.
    layer = copy(generator)
    if data.path:
        draw_trace(data.image.data, data)
    layer._drawables = [d for d in generator._drawables
                        if d not in ("charger", "vacuum_position", "path", "room_names")]
    image = data.image
    trim = generator._image_config.trim
    mask = Image.frombytes("L", (width, height), bytes(grid)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    mask = mask.crop((int(trim.left*width/100), int(trim.top*height/100),
                      width-int(trim.right*width/100), height-int(trim.bottom*height/100)))
    blocked = Image.new("L", image.data.size)
    avoid = ImageDraw.Draw(blocked)
    scale = image.dimensions.scale
    pen = ImageDraw.Draw(image.data)
    robot = data.vacuum_position
    robot = robot.to_img(image.dimensions) if robot else None
    if robot and not (0 <= robot.x < image.data.width and 0 <= robot.y < image.data.height):
        robot = None
    radius = max(4, round(generator._get_size(Size.VACUUM_RADIUS) * scale))
    angle = math.radians(image.dimensions.rotation)
    if robot:
        dx, dy = robot.x-image.data.width/2, robot.y-image.data.height/2
        data._robot_anchor = (dx*math.cos(angle)+dy*math.sin(angle),
                              dy*math.cos(angle)-dx*math.sin(angle), radius,
                              -angle-math.radians(data.vacuum_position.a or 0))
    stroke = max(1, round(scale))
    if data.charger:
        dock = data.charger.to_img(image.dimensions)
        x, y = dock.x, dock.y
        r = max(6, round(generator._get_size(Size.CHARGER_RADIUS) * scale))
        if robot and math.hypot(robot.x-x, robot.y-y) < radius+r+stroke:
            y = robot.y + (radius+r-stroke) * (-1 if robot.y > radius+2*r+2*stroke else 1)
            pen.line((dock.x, dock.y, x, y), fill="white", width=stroke)
        dx, dy = x-image.data.width/2, y-image.data.height/2
        angle = math.radians(image.dimensions.rotation)
        data._dock_anchor = (dx*math.cos(angle)+dy*math.sin(angle),
                             dy*math.cos(angle)-dx*math.sin(angle), r, radius)
        pen.ellipse((x-r,y-r,x+r,y+r), fill="#171c22", outline="white", width=stroke)
        avoid.ellipse((x-r-2,y-r-2,x+r+2,y+r+2), fill=255)
        pen.polygon([(x+r*u,y+r*v) for u,v in
                     [(0.2,-.75),(-.48,.08),(-.05,.08),(-.2,.75),(.48,-.1),(.05,-.1)]],
                    fill=generator._get_color(SupportedColor.CHARGER)[:3])
    if robot and "vacuum_position" in generator._drawables:
        x, y, r = robot.x, robot.y, radius
        avoid.ellipse((x-r-2,y-r-2,x+r+2,y+r+2), fill=255)
    layer.draw_map(data)
    rotation = image.dimensions.rotation
    bounds = data.additional_parameters.get("jonr_bounds")
    if bounds and rotation % 90 == 0:
        data._jonr_zone_frame = [
            bounds[0] + int(trim.left*width/100), bounds[1] + int(trim.top*height/100),
            *mask.size, rotation % 360,
        ]
    mask = mask.rotate(rotation, expand=True)
    # Interactive pins depend only on room geometry, never on moving icons.
    data._jonr_room_mask = mask.copy()
    blocked = blocked.rotate(rotation, expand=True).resize(mask.size, Image.Resampling.BOX)
    mask.paste(0, mask=blocked.point(lambda v: 255 if v else 0))
    data._jonr_mask = mask


def draw_trace(image, data):
    """Blend once so crossing and repeated passes stay equally subtle."""
    dims = data.image.dimensions
    width = max(1, round(dims.scale * 0.65))
    opacity = Image.new("L", image.size)
    pen = ImageDraw.Draw(opacity)
    for segment in data.path.path:
        points = [p.to_img(dims) for p in segment]
        if len(points) > 1:
            pen.line([(round(p.x), round(p.y)) for p in points],
                     fill=95, width=width, joint="curve")
    image.paste("white", (0, 0, *image.size), opacity)
