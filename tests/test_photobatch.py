import hashlib
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parents[1]))
import photobatch as pb


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.src, self.out = Path(self.tmp.name).resolve() / "in", Path(self.tmp.name).resolve() / "out"
        self.src.mkdir()

    def photo(self, name="a.jpg", size=(800, 400), color="#336699", mode="RGB", **kw):
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new(mode, size, color).save(path, **kw)
        return path

    def noise(self, name="n.jpg", size=(600, 600)):
        Image.effect_noise(size, 90).convert("RGB").save(self.src / name, quality=95)

    def run_cli(self, *args):
        with redirect_stdout(StringIO()) as out, redirect_stderr(StringIO()) as err:
            code = pb.main([str(self.src), "-o", str(self.out), "--jobs", "1", *args])
        return code, out.getvalue() + err.getvalue()

    def result(self, name="a.webp"):
        with Image.open(self.out / name) as i:
            i.load()
            return i


class Sizes(Base):
    def test_modes(self):
        self.photo()
        for args, want in ((["--size", "200x200"], (200, 100)), (["--size", "200x"], (200, 100)), (["--size", "x100"], (200, 100)), (["--size", "200x200", "--mode", "crop"], (200, 200)), (["--size", "200х300", "--mode", "pad"], (200, 300)), (["--size", "5000x5000"], (800, 400))):
            self.assertEqual(self.run_cli("--force", *args)[0], 0)
            self.assertEqual(self.result().size, want, args)

    def test_phone_rotation_and_private_data(self):
        exif = Image.Exif()
        exif[0x0112] = 6
        exif[0x010F] = "Телефон"
        self.photo(exif=exif)
        self.run_cli()
        image = self.result()
        self.assertEqual(image.size, (400, 800))
        self.assertEqual(len(image.getexif()), 0)

    def test_weight_limit(self):
        self.noise()
        self.run_cli("--max-kb", "200", "--format", "jpg")
        self.assertLessEqual((self.out / "n.jpg").stat().st_size, 200 * 1024)
        code, text = self.run_cli("--max-kb", "1", "--force")
        self.assertIn("тяжелее предела", text)


class Colors(Base):
    def test_transparency(self):
        self.photo("t.png", mode="RGBA", color=(255, 0, 0, 0))
        self.run_cli()
        self.assertEqual(self.result("t.webp").convert("RGBA").getpixel((5, 5))[3], 0)
        self.run_cli("--format", "jpg", "--background", "#00ff00")
        r, g, b = self.result("t.jpg").getpixel((5, 5))
        self.assertTrue(g > 250 and r < 5 and b < 5)

    def test_odd_modes(self):
        for mode, color in (("CMYK", (0, 255, 255, 0)), ("L", 100), ("P", 3), ("1", 1)):
            self.photo(f"{mode}.tif", mode=mode, color=color)
        code, text = self.run_cli("--text", "знак")
        self.assertEqual(code, 0, text)
        self.assertEqual(len(list(self.out.iterdir())), 4)


class Marks(Base):
    def diff(self, *args):
        self.photo(color="#000000")
        self.run_cli("--force", "--format", "png", *args)
        return self.result("a.png").convert("L").point(lambda v: 255 if v > 20 else 0).getbbox()

    def test_text_in_corner(self):
        x0, y0, x1, y1 = self.diff("--text", "Магазин")
        self.assertTrue(x0 > 560 and y0 > 250 and x1 < 800 and y1 < 400)
        self.assertLess(self.diff("--text", "Магазин", "--place", "top-left")[0], 60)

    def test_logo(self):
        logo = Path(self.tmp.name) / "logo.png"
        Image.new("RGBA", (50, 50), "#ffffff").save(logo)
        x0, y0, x1, y1 = self.diff("--logo", str(logo), "--place", "center", "--scale", "10")
        self.assertEqual((x1 - x0, y1 - y0), (80, 80))
        self.assertAlmostEqual((x0 + x1) / 2, 400, delta=2)


class Files(Base):
    def test_sources_untouched_names_kept_apart(self):
        a, b = self.photo("a.jpg"), self.photo("a.png")
        self.photo("папка/a.jpg")
        before = [hashlib.md5(p.read_bytes()).hexdigest() for p in (a, b)]
        self.run_cli()
        self.assertEqual({p.relative_to(self.out).as_posix() for p in self.out.rglob("*.webp")}, {"a.webp", "a-2.webp", "папка/a.webp"})
        self.assertEqual([hashlib.md5(p.read_bytes()).hexdigest() for p in (a, b)], before)

    def test_bad_file_does_not_stop_others(self):
        self.photo()
        (self.src / "b.jpg").write_text("не картинка")
        code, text = self.run_cli()
        self.assertEqual(code, 1)
        self.assertIn("повреждён", text)
        self.assertEqual([p.name for p in self.out.iterdir()], ["a.webp"])

    def test_several_processes_give_the_same_files(self):
        for n in range(4):
            self.photo(f"{n}.jpg", (300, 200), f"#{n}{n}6699")
        self.run_cli("--size", "100x")
        alone = {p.name: p.read_bytes() for p in self.out.iterdir()}
        code, text = self.run_cli("--size", "100x", "--force", "--jobs", "2")
        self.assertEqual((code, len(alone)), (0, 4), text)
        self.assertEqual({p.name: p.read_bytes() for p in self.out.iterdir()}, alone)

    def test_skip_and_rename(self):
        for n in range(11):
            self.photo(f"f{n:02}.jpg", (20, 20))
        self.run_cli("--rename", "товар-{n}")
        self.assertTrue((self.out / "товар-01.webp").exists() and (self.out / "товар-11.webp").exists())
        self.assertIn("пропущено: 11", self.run_cli("--rename", "товар-{n}")[1])

    def test_wrong_options(self):
        for args in (["--size", "0x0"], ["--mode", "crop"], ["--rename", "a"], ["--rename", "../{n}"], ["--background", "синенький"], ["--max-kb", "5", "--format", "png"], ["--output", str(self.src)]):
            with self.assertRaises(SystemExit), redirect_stderr(StringIO()):
                pb.main([str(self.src), *args])


if __name__ == "__main__":
    unittest.main()
