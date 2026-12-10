"""The MetaKat overview figures, drawn as SVG by hand so that they stay compact.

deployment.svg  the service: clients, the MetaKat API on DocAPI, the workers and the VLM servers
pipeline.svg    the worker's pipeline: the four stages from the batch to the output

Run `python3 images/diagrams.py` after changing this file and commit the SVGs with it. Sized for an
A4 text width, where FS = 1.54 gives about 9 pt box text. The PDF manual converts the SVGs to PDF.
"""
from pathlib import Path
from xml.sax.saxutils import escape

FONT = "Times New Roman, Liberation Serif, Tinos, serif"
INK = "#2b2b2b"
ARROW = "#4a4a4a"
FS = 1.54  # font scale

GROUPS = {
    "server": ("#eef3fb", "#5b7db1"),
    "gpu": ("#edf7f0", "#4a9a6a"),
    "ext": ("#fdf3e6", "#cf8a2e"),
    "doc": ("#f4f4f6", "#8a8a96"),
    "toc": ("#ffffff", "#8a8a96"),
    # pipeline stages
    "f2": ("#f7f0e8", "#8a5a32"),
    "f3": ("#f4f0fa", "#7d5ba6"),
    "f4": ("#eaf5f6", "#2b8a99"),   # stage 4 as a whole; its parts have their own colours below
    "f4c": ("#fbf0f5", "#b8457e"),
    "f4t": ("#fdf7dc", "#b39000"),
    "f4a": ("#fdecec", "#c62828"),   # contents assembly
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

    def box(self, x, y, w, h, lines, size=17, stack=False, dashed=False, kind=None):
        if stack:
            for d in (24, 12):
                self.parts.append(f'<rect x="{x + d}" y="{y - d}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.2"/>')
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        fill, stroke, sw = (*GROUPS[kind], 2.2) if kind else ("#fff", INK, 1.5)
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        self.text(x + w / 2, y + h / 2, lines, size)

    def cylinder(self, x, y, w, h, lines, size=15):
        ry = 9
        self.parts.append(
            f'<path d="M{x},{y + ry} v{h - 2 * ry} a{w / 2},{ry} 0 0 0 {w},0 v{-(h - 2 * ry)}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>'
            f'<ellipse cx="{x + w / 2}" cy="{y + ry}" rx="{w / 2}" ry="{ry}" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
        self.text(x + w / 2, y + h / 2 + ry / 2, lines, size)

    def arrow(self, pts, dashed=False, both=False, label=None, at=None, size=14, anchor="middle", head=True, dotted=False):
        d = "M" + " L".join(f"{px},{py}" for px, py in pts)
        dash = ' stroke-dasharray="6 5"' if dashed else ' stroke-dasharray="1.8 4.5" stroke-linecap="round"' if dotted else ""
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


DEPLOYMENT = {
    "en": dict(
        client=[("MetaCheck", "b"), ("and other client", "i"), ("apps and scripts", "i")],
        admin=["Administrator"],
        server="Local API server", api=[("MetaKat API", "b"), ("on DocAPI", "i")],
        volume=["Data volume:", "jobs, results,", "engines"],
        gpu="Local GPU servers", worker=[("MetaKat Worker", "b"), ("any number", "i")],
        inference=[("Inference API", "b"), ("OpenAI-compatible", "i")], local=["Local VLM (vLLM)"],
        ext="External VLM servers",
        providers=[("Model providers", "b"), ("commercial: OpenAI, Google, Anthropic", "i"),
                   ("open models: Qwen, Mistral, Llama", "i"), ("a local Czech provider", "i")],
        l_client=["create jobs,", "upload pages,", "download results"], l_admin=["API keys, engine packages"],
        l_worker=["lease a job,", "download files", "and engine,", "upload the result"],
        l_vlm=[("optional: part of the", "i"), ("work done by a VLM", "i")], l_local=["local"], l_ext=["external"],
        prompts=[("Prompts", "b"), ("following the NDK DMF", "i"), ("and description rules", "i")]),
}


def deployment(path, lang="en"):
    # Grid: columns clients (20–250) | local API server (330–650, axis x = 490) | gap with labels (axis x = 745)
    # | local GPU servers (840–1180, axis x = 1005), the MetaKat Worker stack enveloping its inference API and local VLM. Row A (y = 135): MetaCheck, MetaKat API, MetaKat Worker;
    # row B (y = 320): administrator, storage, inference API; row C (y = 524): model providers (external VLM
    # servers under the API server) and, below the junction, the local VLM.
    t = DEPLOYMENT[lang]
    s = Svg(1200, 655)
    ya, yb, yc, yj = 135, 320, 545, 445
    yi = yb  # inference API on row B with the storage and the administrator
    xs, xg = 490, 996
    yt = ya - 40 - 24  # common top of MetaCheck, MetaKat API and the rearmost MetaKat Worker box
    m = 20  # margin between a colour group and the white boxes inside it, the same in all three
    # clients
    s.box(20, yt, 230, 110, t["client"], size=16)
    s.box(20, yb - 35, 230, 70, t["admin"])
    # local API server
    s.group(xs - 150 - m, 15, 300 + 2 * m, 380 + m - 15, t["server"], "server")
    # the MetaKat API envelops its database and data volume, as the workers envelop their VLM parts
    s.box(xs - 150, yt, 300, 380 - yt, [])
    s.text(xs, ya, t["api"])
    # the database and the data volume fill the API box below its name
    ct = ya + 82
    s.cylinder(xs - 142, ct, 137, 370 - ct, ["PostgreSQL"], size=15)
    s.cylinder(xs + 5, ct, 137, 370 - ct, t["volume"], size=13)
    s.arrow([(xs - 73.5, ya + 32), (xs - 73.5, ct)], both=True)
    s.arrow([(xs + 73.5, ya + 32), (xs + 73.5, ct)], both=True)
    # local GPU servers: the workers, their inference API and the locally deployed models
    # the workers envelop their inference API and the local VLM; the stack ends with the providers and Prompty (row C)
    s.group(xg - 136 - m, 15, 272 + 24 + 2 * m, yc + 75 + m - 15, t["gpu"], "gpu")
    s.box(xg - 136, ya - 40, 272, yc + 75 - (ya - 40), [], stack=True)
    s.text(xg, ya, t["worker"])
    s.box(xg - 115, yi - 35, 230, 70, t["inference"], size=16)
    s.box(xg - 115, yc + 2, 230, 58, t["local"], size=15)
    # external VLM servers
    s.group(40 - m, yc - 75 - 55, 430 + 2 * m, 150 + 55 + m, t["ext"], "ext")
    s.box(40, yc - 75, 430, 150, t["providers"], size=15)
    # the prompts, one per task: external VLM always get them (solid), a local VLM only when it is a general model
    # rather than one fine-tuned to the task (dotted); the requests themselves go from the inference API (dashed)
    s.box(545, yc - 50, 245, 100, t["prompts"], size=15, stack=True)
    # flows
    s.arrow([(250, ya - 15), (xs - 150, ya - 15)], both=True)
    s.arrow([(250, yb), (290, yb), (290, ya + 15), (xs - 150, ya + 15)], both=True)
    s.arrow([(xs + 150, ya), (xg - 136, ya)], both=True)
    s.arrow([(xg, 232), (xg, yi - 35)], dashed=True, both=True)
    s.arrow([(xg, yi + 35), (xg, yj)], dashed=True, head=False, both=True)
    s.parts.append(f'<circle cx="{xg}" cy="{yj}" r="5" fill="{ARROW}"/>')
    s.arrow([(xg, yj), (xg, yc + 2)], dashed=True)
    s.arrow([(xg, yj), (400, yj), (400, yc - 75)], dashed=True)
    s.arrow([(545, yc), (470, yc)])
    s.arrow([(802, yc + 31), (xg - 115, yc + 31)], dotted=True)  # past the stacked prompt boxes
    # labels
    s.text(135, yt + 110 + 52, t["l_client"], size=14)
    s.text(135, yb + 35 + 24, t["l_admin"], size=14)
    s.text(745, ya + 66, t["l_worker"], size=14)
    s.text(xg, 202, t["l_vlm"], size=14)
    s.text(xg + 10, (yj + yc + 2) / 2, t["l_local"], size=14, anchor="start")
    s.text((667.5 + xg - 136 - m) / 2, yj - 14, t["l_ext"], size=14)  # in the gap left of the GPU group
    s.save(path)


PIPELINE = {
    "en": dict(std="standard", vlm="standard or VLM",
               batch=[("Batch", "b"), "page images, OCR (ALTO),", "optional metadata"],
               pagenum="1. Page numbers", types="2. Page types and document boundaries",
               doc="For each separated document", l_doc=["single books, volumes, periodical issues"],
               biblio=[("3. Bibliographic", "b"), ("metadata", "b")], toc="4. Table of contents",
               tocpages="Extraction: TOC pages", targets="Destination: opening pages",
               assembly=[("Alignment", "b"), "TOC entries linked to opening", "pages, or opening pages only"],
               output="Output: MetaKat JSON and MODS records following NDK"),
}


def pipeline(path, lang="en"):
    t = PIPELINE[lang]
    s = Svg(1200, 547)
    std, vlm = (t["std"], "i"), (t["vlm"], "i")
    # row 1: batch, page numbers, page types
    s.box(20, 20, 290, 96, t["batch"], size=15)
    s.box(350, 20, 290, 96, [(t["pagenum"], "b"), std], size=16)
    s.box(690, 20, 490, 96, [(t["types"], "b"), std], size=16, kind="f2")
    s.arrow([(310, 68), (350, 68)])
    s.arrow([(640, 68), (690, 68)])
    # row 2: the documents (axis y = 352)
    y2 = 352
    s.group(20, 175, 1160, 275, t["doc"], "doc", right=True)
    s.arrow([(935, 116), (935, 150), (175, 150), (175, y2 - 46)], label=t["l_doc"], at=(555, 142))
    s.box(40, y2 - 46, 270, 92, t["biblio"] + [vlm], size=15, kind="f3")
    s.group(332, 230, 828, 204, t["toc"], "f4", stage=True)
    # extraction (TOC pages) and destination (opening pages) are read independently and both feed alignment;
    # a document need not have TOC pages (dashed)
    s.box(390, y2 - 68, 300, 62, [t["tocpages"], vlm], size=15, dashed=True, kind="f4t")
    s.box(390, y2 + 6, 300, 62, [t["targets"], vlm], size=15, kind="f4c")
    s.box(770, y2 - 59, 370, 118, t["assembly"] + [std], size=15, kind="f4a")
    s.arrow([(310, y2), (361, y2), (361, y2 + 37), (390, y2 + 37)])
    s.arrow([(361, y2), (361, y2 - 37), (390, y2 - 37)], dashed=True)
    s.arrow([(690, y2 - 37), (770, y2 - 37)], dashed=True)
    s.arrow([(690, y2 + 37), (770, y2 + 37)])
    # output
    s.arrow([(1020, 450), (1020, 475)])
    s.box(260, 475, 920, 56, [(t["output"], "")], size=16)
    # the whole pipeline inside an enveloping MetaKat Worker group (the worker of the deployment figure, zoomed in),
    # coloured like the GPU servers there
    k, ox, oy = 0.965, 22, 58
    inner = "".join(s.parts)
    s.parts = []
    s.h = round(oy + 547 * k + 14)
    s.group(6, 6, 1188, s.h - 12, "MetaKat Worker", "gpu")
    s.parts.append(f'<g transform="translate({ox},{oy}) scale({k})">{inner}</g>')
    s.save(path)


if __name__ == "__main__":
    here = Path(__file__).parent
    deployment(here / "deployment.svg")
    pipeline(here / "pipeline.svg")
