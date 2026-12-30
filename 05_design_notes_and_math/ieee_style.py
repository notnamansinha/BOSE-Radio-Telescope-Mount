# SPDX-License-Identifier: MIT
"""Shared IEEE-style look for every figure and table in the BOSE mount write-up.

Serif type (Times New Roman, STIX for math), black and greys only, boxed axes with
inward ticks on all four sides, no titles inside plots. Captions are set under the
figure ("Fig. n.") and above the table ("TABLE I"), the way IEEE papers do it.
"""
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLACK, DARK, MID, LIGHT, PALE = "#000000", "#404040", "#7f7f7f", "#bfbfbf", "#e6e6e6"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 11,
    "axes.titlesize": 11,
    "axes.labelsize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 9.5,
    "axes.linewidth": 0.8,
    "axes.edgecolor": BLACK,
    "axes.labelcolor": BLACK,
    "text.color": BLACK,
    "xtick.color": BLACK,
    "ytick.color": BLACK,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.top": True,
    "ytick.right": True,
    "xtick.minor.visible": True,
    "ytick.minor.visible": True,
    "xtick.major.size": 4,
    "ytick.major.size": 4,
    "xtick.minor.size": 2,
    "ytick.minor.size": 2,
    "lines.linewidth": 1.2,
    "lines.markersize": 4.5,
    "legend.frameon": True,
    "legend.edgecolor": BLACK,
    "legend.fancybox": False,
    "legend.framealpha": 1.0,
    "grid.color": PALE,
    "grid.linewidth": 0.6,
    "grid.linestyle": "-",
    "savefig.dpi": 300,
    "figure.dpi": 100,
})


def _content_bottom(ax, renderer):
    """Lowest point (display pixels) of what is drawn in an axes: its tight bbox when the axis is
    shown, otherwise the drawn artists only, so an empty frame below a diagram does not count."""
    if ax.axison:
        return ax.get_tightbbox(renderer).y0
    import math
    from matplotlib.axis import Axis
    from matplotlib.spines import Spine
    ys = []
    for art in ax.get_children():
        if art is ax.patch or isinstance(art, (Axis, Spine)) or not art.get_visible():
            continue
        try:
            bb = art.get_window_extent(renderer)
        except Exception:
            continue
        if math.isfinite(bb.y0) and (bb.width > 0 or bb.height > 0):
            ys.append(bb.y0)
    return min(ys) if ys else ax.get_window_extent(renderer).y0


def caption(fig, label, text, y=None, width=110, size=10):
    """IEEE figure caption under the plot: 'Fig. 3.  Text...' (small, justified look).

    By default the caption is set one caption-line gap below the tight bounding box of all
    the axes (tick labels and axis labels included), so every figure has the same spacing;
    save() then trims the page to the caption. Pass y (figure fraction) to place it by hand.
    """
    body = textwrap.fill("%s  %s" % (label, text), width=width)
    if y is not None:
        fig.text(0.5, y, body, ha="center", va="bottom", fontsize=size, linespacing=1.3)
        return
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    y0 = min(_content_bottom(a, r) for a in fig.axes) / fig.bbox.height     # figure fraction
    gap = size * 1.3 / 72 / fig.get_figheight()                             # one caption line
    fig._ieee_caption = fig.text(0.5, y0 - gap, body, ha="center", va="top", fontsize=size, linespacing=1.3)


def save(fig, path):
    cap = getattr(fig, "_ieee_caption", None)
    if cap is None:
        fig.savefig(path, dpi=300, facecolor="white")
    else:
        from matplotlib.transforms import Bbox
        fig.canvas.draw()
        bottom = cap.get_window_extent(fig.canvas.get_renderer()).y0 / fig.dpi - 0.12   # inches
        fig.savefig(path, dpi=300, facecolor="white",
                    bbox_inches=Bbox([[0, bottom], [fig.get_figwidth(), fig.get_figheight()]]))
    plt.close(fig)


def table_image(path, number, title, header, rows, col_align=None, col_widths=None, notes=None,
                width_in=7.2, row_h=0.30, font=10.5):
    """Render a three-line (booktabs) IEEE table as an image.

    number: 'I', 'II', ...; title: set in small caps under 'TABLE n'.
    header: list of column headers; rows: list of lists (strings). A row whose first cell is empty
    continues the cell text of the row above and is set at 1.15 x the font size, as are the notes.
    """
    ncol = len(header)
    col_align = col_align or (["left"] + ["right"] * (ncol - 1))
    col_widths = col_widths or [1.0 / ncol] * ncol
    tot = sum(col_widths)
    col_widths = [w / tot for w in col_widths]
    n_note = len(notes or [])
    cont_h = 1.15 * font / 72                    # continuation line inside a cell, inches
    note_h = 1.15 * font * 0.82 / 72             # footnote line pitch, inches
    is_cont = [not isinstance(r, str) and k > 0 and r[0] == "" for k, r in enumerate(rows)]
    n_full = len(rows) - sum(is_cont)
    h_in = (0.95 + row_h * (n_full + 1.2 + 0.15 * sum(isinstance(r, str) for r in rows)) + cont_h * sum(is_cont)
            + (note_h * n_note + 0.10 if n_note else 0))
    fig = plt.figure(figsize=(width_in, h_in))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    ax.set_xlim(0, 1); ax.set_ylim(0, h_in)
    y = h_in - 0.22
    ax.text(0.5, y, "TABLE %s" % number, ha="center", va="top", fontsize=font)
    y -= 0.25
    ax.text(0.5, y, title.upper(), ha="center", va="top", fontsize=font * 0.86, fontvariant="small-caps")
    y -= 0.36
    L, R = 0.04, 0.96
    span = R - L
    ax.plot([L, R], [y, y], color=BLACK, lw=1.3)
    xs = [L]
    for w in col_widths:
        xs.append(xs[-1] + w * span)
    def put_row(cells, yy, bold=False):
        for j, c in enumerate(cells):
            a = col_align[j]
            pad = 0.008
            x = xs[j] + pad if a == "left" else (xs[j + 1] - pad if a == "right" else (xs[j] + xs[j + 1]) / 2)
            ax.text(x, yy, c, ha=a, va="center", fontsize=font, fontweight="bold" if bold else "normal")
    y -= row_h * 0.62
    put_row(header, y)
    y -= row_h * 0.62
    ax.plot([L, R], [y, y], color=BLACK, lw=0.7)
    for k, r in enumerate(rows):
        if is_cont[k]:                  # next line of the cells above: tight line pitch
            put_row(r, y - cont_h + row_h * 0.38)
            y -= cont_h
            continue
        if isinstance(r, str):          # spanning subheading, set off by a thin midrule
            y -= row_h * 0.15
            ax.plot([L, R], [y, y], color=BLACK, lw=0.5)
            y -= row_h * 0.5
            ax.text(L + 0.008, y - row_h * 0.12, r, ha="left", va="center", fontsize=font, style="italic")
            y -= row_h * 0.5
            continue
        y -= row_h * 0.5
        put_row(r, y - row_h * 0.12)
        y -= row_h * 0.5
    y -= row_h * 0.15
    ax.plot([L, R], [y, y], color=BLACK, lw=1.3)
    for k, nt in enumerate(notes or []):
        ax.text(L, y - 0.12 - note_h * k, nt, ha="left", va="top", fontsize=font * 0.82)
    fig.savefig(path, dpi=300, facecolor="white")
    plt.close(fig)
