"""Create a bounded, in-memory visual message for a task-provided drawing."""
import base64
from io import BytesIO
from PIL import Image, ImageOps

MAX_PIXELS = 64_000_000


def visual_message(data, path, crop=None):
    with Image.open(BytesIO(data)) as opened:
        if opened.width * opened.height > MAX_PIXELS:
            raise ValueError("Image exceeds the supported inspection size")
        image = opened if opened.getexif().get(274, 1) == 1 else ImageOps.exif_transpose(opened)
        width, height = image.size
        if crop is not None:
            if len(crop) != 4 or any(type(x) is not int for x in crop):
                raise ValueError("Supply four integer crop coordinates")
            left, top, right, bottom = crop
            if not (0 <= left < right <= width and 0 <= top < bottom <= height):
                raise ValueError(f"Crop outside the {width} by {height} source")
            image = image.crop(crop)
        source_width, source_height = image.size
        image.thumbnail((1600,1600), Image.Resampling.LANCZOS)
        rgba = image.convert("RGBA")
        white = Image.new("RGB", rgba.size, "white")
        white.paste(rgba, mask=rgba.getchannel("A"))
        stream = BytesIO()
        white.save(stream, format="PNG")
        kind = "png"
        if stream.tell() > 750_000:
            stream = BytesIO()
            white.save(stream, format="JPEG", quality=86)
            kind = "jpeg"
    left, top = crop[:2] if crop else (0, 0)
    caption = (f"Task drawing {path}, source {width}x{height}; "
               f"region {crop or [0,0,width,height]}; displayed {white.width}x{white.height}. "
               f"Source pixels = ({left} + x * {source_width/white.width:.6g}, "
               f"{top} + y * {source_height/white.height:.6g}). "
               "Request any detailed crop in source pixels.")
    encoded = base64.b64encode(stream.getvalue()).decode("ascii")
    return {"role":"user","content":[{"type":"text","text":caption},
            {"type":"image_url","image_url":{"url":f"data:image/{kind};base64,{encoded}"}}]}


def retain_recent(messages, limit=3):
    images = [m for m in messages if isinstance(m.get("content"), list)
              and any(b.get("type")=="image_url" for b in m["content"] if isinstance(b,dict))]
    for message in images[:-limit]:
        captions = [b["text"] for b in message["content"] if b.get("type") == "text"]
        message["content"] = "Earlier image view: " + " ".join(captions)
