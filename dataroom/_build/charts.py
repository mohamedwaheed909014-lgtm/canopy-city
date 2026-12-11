"""Charts and diagrams for the reports and the pitch deck. Model numbers come from the
recalculated financial model (model.json). Palette: dataviz reference slots 1-3."""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

M = json.load(open(sys.argv[1])); OUT = sys.argv[2]
S1, S2, S3 = "#257de0", "#f47230", "#00b894"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
GREEN = "#1F5E3B"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2,
                     "axes.spines.top": False, "axes.spines.right": False})
SC = [("Downside", S2), ("Base", S1), ("Upside", S3)]
months = list(range(1, 49))

def line_chart(key, fname, title, ylabel, scale=1e6, fmt="EGP {:.1f}M"):
    fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=200)
    for name, col in SC:
        ys = [v / scale for v in M[name][key]]
        ax.plot(months, ys, color=col, lw=2)
        ax.text(48.6, ys[-1], f"{name} " + fmt.format(ys[-1]), color=TXT, va="center", fontsize=9)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.grid(axis="y", color=GRID, lw=0.8); ax.set_xlim(1, 48)
    ax.set_xticks([1, 12, 24, 36, 48]); ax.set_xlabel("Month"); ax.set_ylabel(ylabel)
    ax.set_title(title, loc="left", color=TXT, fontsize=11, fontweight="bold")
    fig.tight_layout(); fig.savefig(f"{OUT}/{fname}", bbox_inches="tight"); plt.close(fig)

line_chart("MRR (care + B2B)", "mrr.png", "Monthly recurring revenue by scenario (EGP, net of VAT)", "EGP millions")
line_chart("Cash at end of month", "cash.png", "Cash balance by scenario (EGP 3M pre-seed in month 3)", "EGP millions")
line_chart("Active care subscribers (end of month)", "subs.png", "Active care subscribers by scenario", "Homes", 1, "{:,.0f}")

# Retention curves (same formula as the Retention sheet)
fig, ax = plt.subplots(figsize=(7.5, 3.4), dpi=200)
for (name, col), (floor, dec) in zip(SC, [(0.30, 0.80), (0.45, 0.78), (0.55, 0.75)]):
    xs = list(range(0, 25)); ys = [100 * (floor + (1 - floor) * dec ** x) for x in xs]
    ax.plot(xs, ys, color=col, lw=2); ax.text(24.4, ys[-1], f"{name}: flattens at {floor:.0%}", va="center", fontsize=9)
ax.axhline(40, color="#999999", lw=0.8, ls="--"); ax.text(0.3, 41.5, "Minimum floor for the model to work: 40%", fontsize=8, color=TXT2)
ax.set_ylim(0, 105); ax.set_xlim(0, 24); ax.grid(axis="y", color=GRID)
ax.set_xlabel("Months since subscribing"); ax.set_ylabel("% of cohort still subscribed")
ax.set_title("Target retention curves for monthly cohorts of care subscribers", loc="left", fontweight="bold", fontsize=11)
fig.tight_layout(); fig.savefig(f"{OUT}/retention.png", bbox_inches="tight"); plt.close(fig)

# Positioning map
fig, ax = plt.subplots(figsize=(6.5, 5), dpi=200)
pts = [("Buy a sapling yourself\n(do nothing / DIY)", 1.2, 0.8), ("Nursery with planting", 2.9, 2.0),
       ("Freelance gardener\n(cash, informal)", 2.0, 6.5), ("Landscaping company", 6.8, 7.2),
       ("Compound facility mgmt", 5.5, 4.5), ("Plant-care apps\n(advice only)", 1.5, 3.8),
       ("100 Million Trees /\nNGO street planting", 1.0, 2.6)]
for lab, x, y in pts:
    ax.scatter(x, y, s=70, color="#9c9c9c", edgecolor="white", linewidth=2, zorder=3)
    ax.annotate(lab, (x, y), xytext=(7, 4), textcoords="offset points", fontsize=8.5, color=TXT)
ax.scatter(3.2, 8.8, s=140, color=GREEN, edgecolor="white", linewidth=2, zorder=4)
ax.annotate("Fasilty", (3.2, 8.8), xytext=(9, -4), textcoords="offset points", fontsize=11, fontweight="bold", color=GREEN)
ax.set_xlim(0, 8); ax.set_ylim(0, 10); ax.set_xticks([]); ax.set_yticks([])
ax.set_xlabel("Price per month for a home  →  higher", fontsize=10)
ax.set_ylabel("Accountability for survival  →  higher\n(guarantee, photos, named gardener)", fontsize=9.5)
ax.axhline(5, color=GRID); ax.axvline(4, color=GRID)
ax.set_title("Positioning map: New Cairo home tree care", loc="left", fontweight="bold", fontsize=11)
fig.tight_layout(); fig.savefig(f"{OUT}/positioning.png", bbox_inches="tight"); plt.close(fig)

# Diagram helpers
def box(ax, x, y, w, h, text, fc="#E8F3EC", ec=GREEN, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.4))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=TXT, fontweight="bold" if bold else "normal", wrap=True)
def arrow(ax, a, b, text="", rad=0.0, off=(0, 0)):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=GREEN, lw=1.5, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], text, fontsize=8, color=TXT2, ha="center", va="center")

# Growth loop
fig, ax = plt.subplots(figsize=(8.6, 5.4), dpi=200); ax.set_xlim(-0.2, 10.2); ax.set_ylim(0, 7); ax.axis("off")
nodes = {"a": (5, 6.2, "A home plants a tree\nand subscribes to care"),
         "b": (8.2, 4.4, "Gardener visits twice a month;\nQR tag + photo on WhatsApp"),
         "c": (7.6, 1.2, "Neighbours see the tree, scan the QR,\nowner shares the photo"),
         "d": (2.4, 1.2, "Street bundle: 3+ homes\n= 15% off for all"),
         "e": (1.8, 4.4, "More homes on the same street\n→ denser gardener routes")}
for k, (x, y, t) in nodes.items(): box(ax, x, y, 3.5, 1.05, t, fs=8.5)
arrow(ax, (6.6, 6.0), (8.2, 5.0)); arrow(ax, (8.3, 3.85), (7.8, 1.75))
arrow(ax, (5.82, 1.2), (4.18, 1.2), "~2% of subscribers\nbring a new home\neach month", off=(0, 0.75))
arrow(ax, (2.3, 1.75), (1.7, 3.85)); arrow(ax, (2.0, 5.0), (3.4, 6.0), "lower cost per visit\n→ better margin", off=(-1.3, 0.35))
ax.text(5, 3.4, "Street loop", ha="center", fontsize=14, fontweight="bold", color=GREEN)
ax.text(5, 2.85, "Each turn adds homes AND lowers unit cost", ha="center", fontsize=9, color=TXT2)
fig.savefig(f"{OUT}/growth_loop.png", bbox_inches="tight"); plt.close(fig)

# North star tree
fig, ax = plt.subplots(figsize=(8.8, 4.4), dpi=200); ax.set_xlim(-0.1, 10.1); ax.set_ylim(0, 6); ax.axis("off")
box(ax, 5, 5.2, 5.4, 0.9, "North Star: trees alive under Fasilty care\n(counted monthly, verified by visit photo)", fc="#1F5E3B", ec="#1F5E3B", fs=9.5, bold=True)
ax.texts[-1].set_color("white")
mids = [(1.8, "New trees planted\n(homes × trees/home)"), (5, "Share of trees on a\ncare plan or B2B contract"), (8.2, "12-month tree survival\nrate")]
leaves = [[(0.75, "New homes\n(paid + referral)"), (2.55, "Trees per\norder")],
          [(4.15, "Care opt-in\nat checkout"), (5.85, "Subscriber\nretention")],
          [(7.45, "Visits on time\n(% on schedule)"), (9.25, "Species fit\n(native, low water)")]]
for (x, t), lv in zip(mids, leaves):
    box(ax, x, 3.3, 2.9, 0.95, t, fs=8.5); arrow(ax, (x, 3.8), (5 + (x - 5) * 0.35, 4.72))
    for lx, lt in lv:
        box(ax, lx, 1.25, 1.5, 0.95, lt, fc="white", fs=7.3); arrow(ax, (lx, 1.75), (x + (lx - x) * 0.3, 2.8))
fig.savefig(f"{OUT}/north_star.png", bbox_inches="tight"); plt.close(fig)

# Architecture
fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=200); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
box(ax, 1.3, 4.8, 2.2, 0.9, "Customer\n(web, Arabic/English)", fc="white"); box(ax, 1.3, 2.9, 2.2, 0.9, "Gardener\n(PWA on phone)", fc="white"); box(ax, 1.3, 1.0, 2.2, 0.9, "Ops admin\n(dashboard)", fc="white")
ax.add_patch(FancyBboxPatch((3.1, 0.35), 3.8, 5.4, boxstyle="round,pad=0.02,rounding_size=0.1", fc="#f6faf7", ec=GREEN, lw=1.6, ls="--"))
ax.text(5, 5.25, "Modular monolith\n(Node.js / Express on Vercel)", ha="center", va="center", fontsize=8.5, fontweight="bold", color=GREEN)
for i, t in enumerate(["Catalogue & cart", "Orders & billing", "Scheduling & routes", "Visits & photos", "Reports (B2B)"]):
    box(ax, 5, 4.45 - i * 0.88, 3.2, 0.6, t, fs=8.5)
ext = [(8.5, 4.8, "Paymob\n(cards, wallets, Fawry)"), (8.5, 3.6, "WhatsApp\nCloud API"), (8.5, 2.4, "PostgreSQL\n(Supabase, EU region)"), (8.5, 1.2, "Object storage\n(tree photos)")]
for x, y, t in ext: box(ax, x, y, 2.3, 0.85, t, fc="#eef4fd", ec=S1, fs=8.3)
for y in (4.8, 2.9, 1.0): arrow(ax, (2.45, y), (3.35, y if y != 1.0 else 1.0))
for x, y, t in ext: arrow(ax, (6.65, y), (7.32, y))
fig.savefig(f"{OUT}/architecture.png", bbox_inches="tight"); plt.close(fig)
print("charts done")
