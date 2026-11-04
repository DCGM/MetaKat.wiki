"""MetaKat diagrams drawn as SVG by hand, so that they stay compact.

The deployment diagram exists in English (the wiki's images/deployment.svg) and Czech; the processing diagram in Czech
only. Sized for an A4 text width of 17.2 cm, where FS = 1.54 gives about 10 pt box text in Times New Roman.

python diagrams.py --en images/deployment.svg   # the wiki's deployment diagram
python diagrams.py                              # nasazeni.svg and zpracovani.svg beside this file (or its link)
"""
from pathlib import Path
from xml.sax.saxutils import escape

# Písmo dokumentu (Times New Roman 12 pt); v obrázku vloženém na šířku textu 17,2 cm (A4, okraje 1,9 cm)
# odpovídá FS = 1.54 velikosti cca 10 pt u textu boxů a 9 pt u popisků šipek.
FONT = "Times New Roman, Liberation Serif, Tinos, serif"
INK = "#2b2b2b"
ARROW = "#4a4a4a"
FS = 1.54  # zvětšení písma

GROUPS = {
    "server": ("#eef3fb", "#5b7db1"),
    "gpu": ("#edf7f0", "#4a9a6a"),
    "ext": ("#fdf3e6", "#cf8a2e"),
    "doc": ("#f4f4f6", "#8a8a96"),
    "toc": ("#ffffff", "#8a8a96"),
}


class Svg:
    def __init__(self, w, h, dy=0):
        self.w, self.h, self.dy, self.parts = w, h, dy, []

    def group(self, x, y, w, h, title, kind, right=False, stage=False):
        fill, stroke = GROUPS[kind]
        tx, anchor = (x + w - 12, "end") if right else (x + 12, "start")
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            f'<text x="{tx}" y="{y + 32}" font-size="{16 * FS:.1f}" font-weight="{700 if stage else 600}" fill="{INK if stage else stroke}" '
            f'text-anchor="{anchor}">{escape(title)}</text>')

    def text(self, cx, cy, lines, size=17, anchor="middle"):
        """Lines centred vertically on cy; a line is a str or (str, style) with style in b/i."""
        size *= FS
        lh = size * 1.25
        y0 = cy - lh * (len(lines) - 1) / 2 + size * 0.35
        for i, line in enumerate(lines):
            t, st = (line, "") if isinstance(line, str) else line
            attrs = ' font-weight="700"' if "b" in st else ""
            attrs += ' font-style="italic" fill="#555"' if "i" in st else ""
            self.parts.append(f'<text x="{cx}" y="{y0 + i * lh:.1f}" font-size="{size:.1f}" text-anchor="{anchor}"{attrs}>{escape(t)}</text>')

    def box(self, x, y, w, h, lines, size=17, stack=False, dashed=False):
        if stack:
            for d in (24, 12):
                self.parts.append(f'<rect x="{x + d}" y="{y - d}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.5"{dash}/>')
        self.text(x + w / 2, y + h / 2, lines, size)

    def cylinder(self, x, y, w, h, lines, size=15):
        ry = 9
        self.parts.append(
            f'<path d="M{x},{y + ry} v{h - 2 * ry} a{w / 2},{ry} 0 0 0 {w},0 v{-(h - 2 * ry)}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'
            f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
        self.text(x + w / 2, y + h / 2 + ry / 2, lines, size)

    def arrow(self, pts, dashed=False, both=False, label=None, at=None, size=14, anchor="middle", head=True):
        d = "M" + " L".join(f"{px},{py}" for px, py in pts)
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        start = ' marker-start="url(#a0)"' if both else ""
        self.parts.append(f'<path d="{d}" fill="none" stroke="{ARROW}" stroke-width="1.8"{dash}{' marker-end="url(#a1)"' if head else ""}{start}/>')
        if label:
            lx, ly = at
            size *= FS
            lh = size * 1.2
            for i, t in enumerate(label):
                self.parts.append(
                    f'<text x="{lx}" y="{ly + i * lh}" font-size="{size:.1f}" text-anchor="{anchor}" fill="#333" '
                    f'paint-order="stroke" stroke="#fff" stroke-width="5" stroke-linejoin="round">{escape(t)}</text>')

    def save(self, path):
        head = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
            f'font-family="{FONT}" fill="{INK}">'
            '<defs>'
            f'<marker id="a1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{ARROW}"/></marker>'
            f'<marker id="a0" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M10,0 L0,5 L10,10 z" fill="{ARROW}"/></marker>'
            '</defs>'
            f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>')
        body = f'<g transform="translate(0,{self.dy})">' + "".join(self.parts) + "</g>"
        Path(path).write_text(head + body + "</svg>\n", encoding="utf-8")


NASAZENI = {
    "cs": dict(
        client=[("MetaCheck", "b"), ("i další klientské", "i"), ("aplikace a skripty", "i")],
        admin=["Správce služby"],
        server="Lokální API server", api=[("MetaKat API", "b"), ("nasazení DocAPI", "i")],
        volume=["Datový svazek:", "soubory úloh,", "výsledky,", "balíčky enginů"],
        gpu="Lokální GPU servery", worker=[("MetaKat Worker", "b"), ("libovolný počet", "i")],
        inference=[("Inference API", "b"), ("OpenAI-kompatibilní", "i")], local=["Lokální VLM (vLLM)"],
        ext="Externí VLM servery",
        providers=[("Poskytovatelé modelů", "b"), ("komerční: OpenAI, Google, Anthropic", "i"),
                   ("otevřené modely: Qwen, Mistral, Llama", "i"), ("lokální český poskytovatel", "i")],
        l_client=["založení úlohy,", "nahrání stran,", "stažení výsledku"], l_admin=["API klíče, balíčky enginů"],
        l_worker=["převzetí úlohy,", "stažení souborů", "a enginu,", "nahrání výsledku"],
        l_vlm=["volitelně:", "část zpracování", "provádí VLM"], l_local=["lokálně"], l_ext=["externě"]),
    "en": dict(
        client=[("MetaCheck", "b"), ("and other client", "i"), ("apps and scripts", "i")],
        admin=["Administrator"],
        server="Local API server", api=[("MetaKat API", "b"), ("on DocAPI", "i")],
        volume=["Data volume:", "job files,", "results,", "engines"],
        gpu="Local GPU servers", worker=[("MetaKat Worker", "b"), ("any number", "i")],
        inference=[("Inference API", "b"), ("OpenAI-compatible", "i")], local=["Local VLM (vLLM)"],
        ext="External VLM servers",
        providers=[("Model providers", "b"), ("commercial: OpenAI, Google, Anthropic", "i"),
                   ("open models: Qwen, Mistral, Llama", "i"), ("a local Czech provider", "i")],
        l_client=["create jobs,", "upload pages,", "download results"], l_admin=["API keys, engine packages"],
        l_worker=["lease a job,", "download files", "and engine,", "upload the result"],
        l_vlm=["optional:", "part of the", "work by a VLM"], l_local=["local"], l_ext=["external"]),
}


def nasazeni(path, lang="cs"):
    # Grid: columns clients (20–250) | local API server (330–650, axis x = 490) | gap with labels (axis x = 745)
    # | local GPU servers (840–1180, axis x = 1005). Row A (y = 135): MetaCheck, MetaKat API, MetaKat Worker;
    # row B (y = 320): administrator, storage, inference API; row C (y = 524): model providers (external VLM
    # servers under the API server) and, below the junction, the local VLM.
    t = NASAZENI[lang]
    s = Svg(1200, 665)
    ya, yb, yc, yj = 135, 320, 524, 524
    xs, xg = 490, 1005
    # clients
    s.box(20, ya - 55, 230, 110, t["client"], size=16)
    s.box(20, yb - 35, 230, 70, t["admin"])
    # local API server
    s.group(330, 15, 320, 385, t["server"], "server")
    s.box(xs - 107.5, ya - 40, 215, 80, t["api"])
    s.cylinder(340, yb - 65, 145, 130, ["PostgreSQL"], size=15)
    s.cylinder(495, yb - 65, 145, 130, t["volume"], size=14)
    s.arrow([(412.5, ya + 40), (412.5, yb - 65)], both=True)
    s.arrow([(567.5, ya + 40), (567.5, yb - 65)], both=True)
    # local GPU servers: the workers, their inference API and the locally deployed models
    s.group(840, 15, 340, 635, t["gpu"], "gpu")
    s.box(xg - 130, ya - 40, 260, 80, t["worker"], stack=True)
    s.box(xg - 130, yb - 35, 260, 70, t["inference"], size=16)
    s.box(xg - 130, yc + 50, 260, 60, t["local"], size=15)
    # external VLM servers
    s.group(330, 415, 470, 190, t["ext"], "ext")
    s.box(350, yc - 60, 430, 120, t["providers"], size=15)
    # flows
    s.arrow([(250, ya - 15), (xs - 107.5, ya - 15)], both=True)
    s.arrow([(250, yb), (290, yb), (290, ya + 15), (xs - 107.5, ya + 15)], both=True)
    s.arrow([(xs + 107.5, ya), (xg - 130, ya)], both=True)
    s.arrow([(xg, ya + 40), (xg, yb - 35)], dashed=True, both=True)
    s.arrow([(xg, yb + 35), (xg, yj)], dashed=True, head=False, both=True)
    s.parts.append(f'<circle cx="{xg}" cy="{yj}" r="5" fill="{ARROW}"/>')
    s.arrow([(xg, yj), (xg, yc + 50)], dashed=True)
    s.arrow([(xg, yj), (780, yj)], dashed=True)
    # labels
    s.text(135, ya + 55 + 42, t["l_client"], size=14)
    s.text(135, yb + 35 + 24, t["l_admin"], size=14)
    s.text(745, ya + 66, t["l_worker"], size=14)
    s.text(xg - 10, (ya + 40 + yb - 35) / 2, t["l_vlm"], size=14, anchor="end")
    s.text(xg + 10, (yj + yc + 50) / 2, t["l_local"], size=14, anchor="start")
    s.text(925, yj - 14, t["l_ext"], size=14)
    s.save(path)


def zpracovani(path):
    s = Svg(1200, 547)
    std, vlm = ("standardní", "i"), ("standardní nebo VLM", "i")
    # řada 1: dávka, čísla stran, typy stran
    s.box(20, 20, 290, 96, [("Dávka", "b"), "snímky stran s OCR (ALTO),", "volitelně metadata"], size=15)
    s.box(350, 20, 290, 96, [("1. Čísla stran", "b"), std], size=16)
    s.box(690, 20, 490, 96, [("2. Typy stran a hranice dokumentů", "b"), std], size=16)
    s.arrow([(310, 68), (350, 68)])
    s.arrow([(640, 68), (690, 68)])
    # řada 2: dokumenty (osa y = 352)
    y2 = 352
    s.group(20, 175, 1160, 275, "Pro každý oddělený dokument", "doc", right=True)
    s.arrow([(935, 116), (935, 150), (175, 150), (175, y2 - 46)],
            label=["jednotlivé knihy, díly, čísla periodik"], at=(555, 142))
    s.box(40, y2 - 46, 270, 92, [("3. Bibliografická", "b"), ("metadata", "b"), vlm], size=15)
    s.group(332, 230, 828, 204, "4. Obsahy, kapitoly a články", "toc", stage=True)
    # zpracování cílových stran a stran obsahu jsou nezávislá, obojí vstupuje do sestavení obsahu;
    # strany obsahu v dokumentu nemusí být (přerušovaně)
    s.box(390, y2 - 68, 300, 62, ["Zpracování cílových stran", std], size=15)
    s.box(390, y2 + 6, 300, 62, ["Zpracování stran obsahu", vlm], size=15, dashed=True)
    s.box(770, y2 - 59, 370, 118, [("Sestavení obsahu", "b"), "zarovnáním s položkami obsahu,", "nebo jen z cílových stran", std], size=15)
    s.arrow([(310, y2), (361, y2), (361, y2 - 37), (390, y2 - 37)])
    s.arrow([(361, y2), (361, y2 + 37), (390, y2 + 37)], dashed=True)
    s.arrow([(690, y2 - 37), (770, y2 - 37)])
    s.arrow([(690, y2 + 37), (770, y2 + 37)], dashed=True)
    # výstup
    s.arrow([(1020, 450), (1020, 475)])
    s.box(260, 475, 920, 56, [("Výstup: MetaKat JSON a záznamy MODS podle NDK, volitelně interaktivní PDF", "")], size=16)
    s.save(path)


if __name__ == "__main__":
    import sys
    here = Path(__file__).parent
    if sys.argv[1:2] == ["--en"]:
        # English deployment diagram for the wiki: python diagramy.py --en OUT.svg
        nasazeni(Path(sys.argv[2]), lang="en")
    else:
        nasazeni(here / "nasazeni.svg")
        zpracovani(here / "zpracovani.svg")
