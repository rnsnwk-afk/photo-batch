#!/usr/bin/env python3
"""Готовит папку фотографий к сайту или магазину: размер, формат, водяной знак, вес файла.

Исходные файлы не меняются: результат всегда пишется в отдельную папку.
"""
from __future__ import annotations

import argparse
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps, UnidentifiedImageError

INPUT = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".gif"}
FORMATS = {"webp": "WEBP", "jpg": "JPEG", "png": "PNG"}
PLACES = {"center": (0.5, 0.5), "top-left": (0, 0), "top-right": (1, 0), "bottom-left": (0, 1), "bottom-right": (1, 1)}
Image.MAX_IMAGE_PIXELS = 200_000_000


@dataclass(frozen=True)
class Options:
    size: tuple[int, int] | None = None
    mode: str = "fit"
    background: str = "#ffffff"
    format: str = "webp"
    quality: int = 82
    max_kb: int | None = None
    text: str = ""
    logo: Path | None = None
    place: str = "bottom-right"
    opacity: int = 80
    scale: int = 22


def resize(image: Image.Image, o: Options) -> Image.Image:
    if not o.size:
        return image
    w, h = o.size
    if o.mode == "crop":
        return ImageOps.fit(image, (w, h), Image.Resampling.LANCZOS)
    small = image.copy()
    # маленькие фото не растягиваются: резкости это не добавит
    small.thumbnail((w or image.width, h or image.height), Image.Resampling.LANCZOS)
    if o.mode == "fit":
        return small
    canvas = Image.new("RGBA", (w, h), o.background)
    canvas.paste(small, ((w - small.width) // 2, (h - small.height) // 2), small if small.mode == "RGBA" else None)
    return canvas


def text_mark(text: str, width: int) -> Image.Image:
    size = 100
    font = ImageFont.load_default(size)
    for name in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf", "Roboto-Bold.ttf"):
        try:
            font = ImageFont.truetype(name, size)
            break
        except OSError:
            continue
    box = font.getbbox(text, stroke_width=3)
    mark = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
    # белые буквы с тёмной обводкой видны и на светлом, и на тёмном
    ImageDraw.Draw(mark).text((-box[0], -box[1]), text, font=font, fill="#ffffff", stroke_width=3, stroke_fill="#000000b0")
    return mark.resize((max(1, width), max(1, round(mark.height * width / mark.width))), Image.Resampling.LANCZOS)


def watermark(image: Image.Image, o: Options) -> Image.Image:
    if not o.text and not o.logo:
        return image
    width = max(1, round(image.width * o.scale / 100))
    if o.logo:
        with Image.open(o.logo) as f:
            mark = ImageOps.exif_transpose(f).convert("RGBA")
        mark = mark.resize((width, max(1, round(mark.height * width / mark.width))), Image.Resampling.LANCZOS)
    else:
        mark = text_mark(o.text, width)
    if mark.height > image.height * 0.9:
        mark.thumbnail((image.width, round(image.height * 0.9)), Image.Resampling.LANCZOS)
    mark.putalpha(mark.getchannel("A").point(lambda a: a * o.opacity // 100))
    gap = round(min(image.size) * 0.03)
    px, py = PLACES[o.place]
    x = round(gap + (image.width - mark.width - 2 * gap) * px)
    y = round(gap + (image.height - mark.height - 2 * gap) * py)
    base = image.convert("RGBA")
    base.alpha_composite(mark, (max(0, x), max(0, y)))
    return base


def encode(image: Image.Image, o: Options, icc: bytes | None) -> tuple[bytes, int]:
    """Возвращает файл и качество. С ограничением веса ищет наибольшее подходящее качество."""
    if o.format == "jpg" or (image.mode == "RGBA" and image.getextrema()[3][0] == 255):
        if image.mode == "RGBA":
            flat = Image.new("RGB", image.size, o.background)
            flat.paste(image, mask=image.getchannel("A"))
            image = flat
        else:
            image = image.convert("RGB")

    def save(q: int) -> bytes:
        out = io.BytesIO()
        extra = {"jpg": {"quality": q, "optimize": True, "progressive": True}, "webp": {"quality": q, "method": 4}, "png": {"optimize": True}}[o.format]
        image.save(out, FORMATS[o.format], **extra, **({"icc_profile": icc} if icc else {}))
        return out.getvalue()

    data = save(o.quality)
    if not o.max_kb or len(data) <= o.max_kb * 1024 or o.format == "png":
        return data, o.quality
    low, high, best = 30, o.quality - 1, None
    while low <= high:
        q = (low + high) // 2
        data = save(q)
        if len(data) <= o.max_kb * 1024:
            best, low = (data, q), q + 1
        else:
            high = q - 1
    return best or (save(30), 30)


def process(source: Path, target: Path, o: Options) -> dict:
    result = {"source": source, "target": target, "before": source.stat().st_size}
    try:
        with Image.open(source) as f:
            moving = getattr(f, "n_frames", 1) > 1
            icc = f.info.get("icc_profile")
            if f.mode in ("CMYK", "I;16", "I", "F", "LAB"):
                icc = None  # профиль относится к прежнему цветовому режиму
            image = ImageOps.exif_transpose(f)  # телефон хранит поворот отдельно, без этого фото ляжет набок
            clear = image.mode in ("RGBA", "LA", "PA") or "transparency" in image.info
            image = image.convert("RGBA" if clear else "RGB")
        image = watermark(resize(image, o), o)
        data, quality = encode(image, o, icc)
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(target.name + ".part")
        part.write_bytes(data)
        os.replace(part, target)
        result |= {"after": len(data), "size": image.size, "quality": quality, "heavy": bool(o.max_kb and len(data) > o.max_kb * 1024), "moving": moving}
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, ValueError, SyntaxError) as e:
        result["error"] = "не похоже на картинку или файл повреждён" if isinstance(e, (UnidentifiedImageError, SyntaxError)) else str(e)
    return result


def run(jobs: list[tuple[Path, Path]], o: Options, workers: int):
    """Результаты по мере готовности. Одну фотографию быстрее сделать без отдельных процессов."""
    if workers <= 1 or len(jobs) < 2:
        yield from (process(source, target, o) for source, target in jobs)
        return
    with ProcessPoolExecutor(workers) as pool:
        for job in as_completed([pool.submit(process, source, target, o) for source, target in jobs]):
            yield job.result()


def plan(source: Path, output: Path, extension: str, rename: str | None) -> list[tuple[Path, Path]]:
    files = sorted((p for p in source.rglob("*") if p.is_file() and p.suffix.lower() in INPUT and output not in p.parents and not any(x.startswith(".") for x in p.relative_to(source).parts)), key=lambda p: str(p).lower())
    jobs, taken = [], set()
    for n, path in enumerate(files, 1):
        inner = path.relative_to(source)
        stem = rename.replace("{n}", str(n).zfill(len(str(len(files))))).replace("{name}", path.stem) if rename else path.stem
        target, k = output / inner.parent / f"{stem}.{extension}", 2
        # a.jpg и a.png после смены формата не должны затереть друг друга
        while str(target).lower() in taken:
            target, k = output / inner.parent / f"{stem}-{k}.{extension}", k + 1
        taken.add(str(target).lower())
        jobs.append((path, target))
    return jobs


def parse_size(text: str) -> tuple[int, int]:
    try:
        w, h = (int(x or 0) for x in text.lower().replace("х", "x").split("x"))
        if min(w, h) < 0 or not (w or h) or max(w, h) > 20000:
            raise ValueError
        return w, h
    except ValueError:
        raise argparse.ArgumentTypeError("нужно 1200x800, 1200x или x800") from None


def percent(text: str) -> int:
    if not text.isdigit() or not 1 <= int(text) <= 100:
        raise argparse.ArgumentTypeError("нужно число от 1 до 100")
    return int(text)


def weight(n: int) -> str:
    return f"{n / 1048576:.1f} МБ".replace(".", ",") if n >= 1048576 else f"{n / 1024:.0f} КБ"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="photobatch", description="Готовит папку фотографий: размер, формат, водяной знак, вес.")
    p.add_argument("source", type=Path, help="папка с фотографиями")
    p.add_argument("-o", "--output", type=Path, help="куда сложить (рядом, с припиской «-готово»)")
    p.add_argument("--size", type=parse_size, help="1200x800, 1200x (только ширина) или x800 (только высота)")
    p.add_argument("--mode", choices=("fit", "crop", "pad"), default="fit", help="fit: вписать, crop: обрезать по центру, pad: добавить поля")
    p.add_argument("--background", default="#ffffff", help="цвет полей и подложки (#ffffff)")
    p.add_argument("--format", choices=tuple(FORMATS), default="webp")
    p.add_argument("--quality", type=percent, default=82)
    p.add_argument("--max-kb", type=int, help="предел веса одного файла, КБ")
    p.add_argument("--text", default="", help="текст водяного знака")
    p.add_argument("--logo", type=Path, help="картинка водяного знака, лучше PNG с прозрачным фоном")
    p.add_argument("--place", choices=tuple(PLACES), default="bottom-right")
    p.add_argument("--opacity", type=percent, default=80, help="видимость знака, проценты")
    p.add_argument("--scale", type=percent, default=22, help="ширина знака, проценты от фото")
    p.add_argument("--rename", help="новое имя: {n} номер, {name} старое имя, например товар-{n}")
    p.add_argument("--force", action="store_true", help="заменить уже готовые файлы")
    p.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help=argparse.SUPPRESS)
    a = p.parse_args(argv)
    source = a.source.expanduser().resolve()
    if not source.is_dir():
        p.error(f"нет папки {source}")
    output = (a.output.expanduser() if a.output else source.with_name(source.name + "-готово")).resolve()
    if output == source:
        p.error("папка результата совпадает с исходной")
    if a.mode != "fit" and not (a.size and all(a.size)):
        p.error(f"для --mode {a.mode} нужны ширина и высота, например --size 1000x1000")
    if a.text and a.logo:
        p.error("выберите что-то одно: --text или --logo")
    if a.logo and not a.logo.is_file():
        p.error(f"нет файла {a.logo}")
    if a.max_kb is not None and a.max_kb < 1:
        p.error("--max-kb должен быть больше нуля")
    if a.max_kb and a.format == "png":
        p.error("у PNG нет настройки качества, для --max-kb возьмите webp или jpg")
    if a.rename and (any(c in a.rename for c in '\\/:*?"<>|') or not ("{n}" in a.rename or "{name}" in a.rename)):
        p.error("в --rename нужен {n} или {name}, без знаков \\ / : * ? \" < > |")
    try:
        ImageColor.getrgb(a.background)
    except ValueError:
        p.error(f"цвет «{a.background}» не распознан, пишите #ffffff")
    o = Options(a.size, a.mode, a.background, a.format, a.quality, a.max_kb, a.text, a.logo.resolve() if a.logo else None, a.place, a.opacity, a.scale)
    jobs = plan(source, output, a.format, a.rename)
    todo = [j for j in jobs if a.force or not j[1].exists()]
    if not jobs:
        print("В папке нет фотографий")
        return 1
    if len(todo) < len(jobs):
        print(f"Уже готовы, пропущено: {len(jobs) - len(todo)}. Сделать заново: --force")
    failed, before, after = 0, 0, 0
    for n, r in enumerate(run(todo, o, a.jobs), 1):
        name = r["source"].relative_to(source)
        if "error" in r:
            failed += 1
            print(f"[{n}/{len(todo)}] {name}: {r['error']}", file=sys.stderr)
            continue
        before, after = before + r["before"], after + r["after"]
        remarks = (", тяжелее предела даже при низком качестве" if r["heavy"] else "") + (", взят первый кадр" if r["moving"] else "")
        print(f"[{n}/{len(todo)}] {name} → {r['target'].name}  {r['size'][0]}×{r['size'][1]}, {weight(r['before'])} → {weight(r['after'])}{remarks}")
    if todo:
        saved = f", легче на {100 - after * 100 // before}%" if before and after < before else ""
        print(f"\nГотово: {len(todo) - failed}, с ошибкой: {failed}. {weight(before)} → {weight(after)}{saved}\nПапка: {output}")
    return 1 if failed else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")  # старая консоль Windows знает не все знаки
    sys.exit(main())
