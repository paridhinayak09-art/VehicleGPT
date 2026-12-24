"""Generate diagrams for the VehicleGPT SmartFab internship report."""
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Polygon

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

TNR = {"fontname": "DejaVu Sans"}


def box(ax, x, y, w, h, title, sub="", fc="#EEF3FB", ec="#2F5597", tc="#111111",
        fs=10, subfs=8.2, lw=1.4, bold=True):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.12",
                       fc=fc, ec=ec, lw=lw, zorder=3)
    ax.add_patch(p)
    if sub:
        ax.text(x + w / 2, y + h * 0.63, title, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bold else "normal", color=tc, zorder=4)
        ax.text(x + w / 2, y + h * 0.27, sub, ha="center", va="center",
                fontsize=subfs, color="#333333", zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=fs, fontweight="bold" if bold else "normal", color=tc, zorder=4)


def arrow(ax, p1, p2, text="", color="#2F5597", rad=0.0, both=True, fs=8,
          dx=0.0, dy=0.0, lw=1.4):
    style = "<|-|>" if both else "-|>"
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11,
                        lw=lw, color=color, connectionstyle=f"arc3,rad={rad}",
                        zorder=2)
    ax.add_patch(a)
    if text:
        mx, my = (p1[0] + p2[0]) / 2 + dx, (p1[1] + p2[1]) / 2 + dy
        ax.text(mx, my, text, ha="center", va="center", fontsize=fs,
                color="#222222", zorder=5,
                bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.6))


def canvas(w=10, h=6):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * h / w)
    ax.axis("off")
    return fig, ax


# ---------------------------------------------------------------- architecture
def architecture():
    fig, ax = canvas(10, 7.4)
    H = 74
    ax.text(50, H - 2, "VehicleGPT — Layered System Architecture", ha="center",
            fontsize=13, fontweight="bold")

    # Presentation layer
    box(ax, 3, 55, 94, 13, "Presentation Layer (React 19 + Vite 7, http://localhost:5173)",
        "Assistant Chat  •  Vehicle Data Explorer  •  Simulation Control Center  •  CAN Frame Monitor",
        fc="#E8F1FB", ec="#1F4E79", fs=10, subfs=8.4)
    # API layer
    box(ax, 3, 39, 94, 12, "API Layer (FastAPI, app.py, 127.0.0.1:8000, CORS-restricted)",
        "GET /health  /api/stats  /api/vehicles  •  POST /api/ask  /api/ingest  /api/simulation/*",
        fc="#EAF6EA", ec="#2E7D32", fs=10, subfs=8.2)
    # Logic layer
    box(ax, 3, 21, 30, 14, "Assistant Pipeline",
        "assistant_service • planner\nplan_executor • model_provider\nquery_telemetry", fs=9.3, subfs=7.8)
    box(ax, 35, 21, 30, 14, "Simulation & Ingestion",
        "simulation_engine • ingestion_service\ncan_adapter • someip_adapter\nrecorded_csv_adapter", fs=9.3, subfs=7.8)
    box(ax, 67, 21, 30, 14, "Data Services",
        "telemetry_service • event_store\nhistorical_query_service\nimport_telemetry", fs=9.3, subfs=7.8)
    # Storage layer
    box(ax, 3, 5, 44, 11, "SQLite Database — data/vehiclegpt.db",
        "telemetry (157,013 rows) • vehicle_signals (502,678) • vehicle_events (401)\nchat_history • conversation_state",
        fc="#FFF4E5", ec="#B26A00", fs=9.6, subfs=7.6)
    box(ax, 53, 5, 44, 11, "Offline Data Sources",
        "Eclipse SUMO scenario (city.net.xml, traffic.rou.xml)\ndata/vehicle_telemetry.csv • optional local LLM (Ollama)",
        fc="#FFF4E5", ec="#B26A00", fs=9.6, subfs=7.6)

    arrow(ax, (50, 55), (50, 51), "JSON over HTTP (localhost only)")
    for x in (18, 50, 82):
        arrow(ax, (x, 39), (x, 35), "", both=True)
    arrow(ax, (33, 28), (35, 28), "", both=True)
    arrow(ax, (65, 28), (67, 28), "", both=True)
    arrow(ax, (25, 21), (25, 16), "read / write", both=True)
    arrow(ax, (75, 21), (75, 16), "", both=True)
    ax.text(77.5, 17.8, "ingest", ha="left", fontsize=8, color="#222")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig_architecture.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- pipeline
def pipeline():
    fig, ax = canvas(10, 4.0)
    H = 40
    steps = [
        ("1. Question", "user text + bounded\nconversation context"),
        ("2. Plan", "structured intent:\nintent, vehicles, metric"),
        ("3. Validate", "planner.plan_is_valid\nallowlist check"),
        ("4. Execute", "parameterized SQL on\nread-only SQLite connection"),
        ("5. Ground", "answer built only\nfrom retrieved rows"),
        ("6. Guard", "optional LLM rephrase;\nnumbers must match"),
    ]
    w, gap = 13.6, 2.9
    x = 2.5
    for i, (t, s) in enumerate(steps):
        fc = "#E8F1FB" if i < 5 else "#FFF4E5"
        ec = "#1F4E79" if i < 5 else "#B26A00"
        box(ax, x, 12, w, 16, t, s, fc=fc, ec=ec, fs=9.6, subfs=7.6)
        if i < len(steps) - 1:
            arrow(ax, (x + w, 20), (x + w + gap, 20), both=False)
        x += w + gap
    ax.text(50, 34, "Query-to-Answer Pipeline (grounded, read-only)",
            ha="center", fontsize=11.5, fontweight="bold")
    ax.text(50, 5, "No model output ever reaches SQLite as SQL. Unmatched questions get an honest \"cannot answer\" reply.",
            ha="center", fontsize=8.4, style="italic", color="#333")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig_pipeline.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- schema
def schema():
    fig, ax = canvas(10, 6.2)
    H = 62

    def table(x, y, w, h, name, cols, ec="#1F4E79", hc="#D9E6F7"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.08",
                                    fc="white", ec=ec, lw=1.4, zorder=3))
        ax.add_patch(FancyBboxPatch((x, y + h - 4.2), w, 4.2, boxstyle="round,pad=0.01,rounding_size=0.08",
                                    fc=hc, ec=ec, lw=1.4, zorder=4))
        ax.text(x + w / 2, y + h - 2.1, name, ha="center", va="center",
                fontsize=8.6, fontweight="bold", zorder=5)
        for i, c in enumerate(cols):
            ax.text(x + 1.0, y + h - 6.1 - i * 2.15, c, ha="left", va="center",
                    fontsize=6.9, family="DejaVu Sans Mono", color="#222", zorder=5)

    table(2, 34, 27, 25, "telemetry (SUMO rows)",
          ["PK id  INTEGER", "vehicle_id  TEXT", "time_seconds  REAL", "speed_kmh  REAL",
           "acceleration  REAL", "road_id  TEXT", "lane_id  TEXT", "type / state  TEXT"])
    table(36.5, 34, 27, 25, "vehicle_signals",
          ["PK id  INTEGER", "vehicle_id  TEXT", "signal  TEXT", "value  REAL  unit", "timestamp  TEXT",
           "source  scenario_id", "quality  metadata_json"])
    table(71, 34, 27, 22.5, "vehicle_events",
          ["PK id  INTEGER", "vehicle_id  TEXT", "event_type  TEXT", "severity  TEXT",
           "timestamp  TEXT", "details_json  TEXT", "source  scenario_id"])
    table(2, 4, 27, 19.5, "chat_history",
          ["PK id  INTEGER", "created_at  TEXT", "question  TEXT", "answer  TEXT",
           "mode  success", "conversation_id"])
    table(36.5, 4, 27, 19.5, "conversation_state",
          ["PK conversation_id", "last_intent  TEXT", "last_vehicle_ids", "last_metric  TEXT",
           "updated_at  TEXT"])
    box(ax, 71, 4, 27, 19.5, "Data consistency rules",
        "• ingestion validates every record\n• duplicates rejected by (vehicle, time)\n• batch size limit 500 records\n• API reads through query_only connection",
        fc="#FFF4E5", ec="#B26A00", fs=8.8, subfs=7.3, bold=True)
    ax.text(50, 61, "VehicleGPT — Database Design (logical schema, data/vehiclegpt.db)",
            ha="center", fontsize=11, fontweight="bold")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig_schema.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- CAN frame
def can_frame():
    fig, ax = canvas(10, 3.4)
    H = 34
    fields = [
        ("SOF", "1 bit", 6),
        ("Arbitration ID\n0x100–0x104", "11 bits", 16),
        ("Control\nIDE, FDF, BRS, DLC", "6 + 4 bits", 17),
        ("Data field\n8 bytes", "0–64 bytes", 25),
        ("CRC\nsequence", "15 + 1 bits", 13),
        ("ACK\nslot + delim", "2 bits", 10),
        ("EOF +\nIFS", "10 bits", 11),
    ]
    x = 2.0
    for i, (t, s, w) in enumerate(fields):
        fc = "#E8F1FB" if i % 2 == 0 else "#F3F7FC"
        ax.add_patch(FancyBboxPatch((x, 10), w, 12, boxstyle="round,pad=0.01,rounding_size=0.07",
                                    fc=fc, ec="#1F4E79", lw=1.3, zorder=3))
        ax.text(x + w / 2, 18.0, t, ha="center", va="center", fontsize=8.2, fontweight="bold", zorder=4)
        ax.text(x + w / 2, 13.3, s, ha="center", va="center", fontsize=7.3, color="#333", zorder=4)
        x += w
    ax.text(50, 29.5, "Simulated CAN-FD Frame Layout (11-bit ID, bit-rate switched, DLC = 8 bytes)",
            ha="center", fontsize=10.5, fontweight="bold")
    ax.text(50, 5, "Demo mapping (can_adapter.py): 0x100 vehicle_speed ×10  |  0x101 engine_rpm  |  0x102 battery_temperature ×10  |  0x103 accelerator_pedal  |  0x104 brake_pressure ×10",
            ha="center", fontsize=7.4, color="#222")
    ax.text(50, 1.6, "Software-generated frames only — no physical CAN interface or ECU is used.",
            ha="center", fontsize=7.4, style="italic", color="#444")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig_can_frame.png", bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- 3D iso model
def iso_slabs():
    fig, ax = plt.subplots(figsize=(10, 6.2), dpi=200)
    ax.axis("off")
    ax.set_xlim(-1, 20)
    ax.set_ylim(-1.2, 12.5)

    cos30, sin30 = math.cos(math.radians(30)), math.sin(math.radians(30))

    def P(x, y, z):
        return ((x - y) * cos30 + 4.2, (x + y) * sin30 + z)

    def slab(x0, y0, w, d, z0, h, col_top, col_front, col_side, edge="#1F2D3D"):
        top = [P(x0, y0, z0 + h), P(x0 + w, y0, z0 + h), P(x0 + w, y0 + d, z0 + h), P(x0, y0 + d, z0 + h)]
        front = [P(x0, y0 + d, z0), P(x0 + w, y0 + d, z0), P(x0 + w, y0 + d, z0 + h), P(x0, y0 + d, z0 + h)]
        side = [P(x0 + w, y0, z0), P(x0 + w, y0 + d, z0), P(x0 + w, y0 + d, z0 + h), P(x0 + w, y0, z0 + h)]
        for poly, c, z in ((front, col_front, 3), (side, col_side, 4), (top, col_top, 5)):
            ax.add_patch(Polygon(poly, closed=True, fc=c, ec=edge, lw=1.1, zorder=z))

    def lab(z, title, sub):
        ax.text(14.4, z, title, fontsize=9.6, fontweight="bold", va="center", color="#111")
        ax.text(14.4, z - 0.55, sub, fontsize=7.8, va="center", color="#333")
        ax.plot([12.6, 14.1], [z, z], color="#555", lw=0.8, ls=":")

    slabs = [
        (0.0, 0.8, "#DCE9FA", "#9DBBE3", "#5A7FB5", "Layer 4 — Data & Storage",
         "SQLite DB (402 MB), 5 tables; CSV importer"),
        (1.5, 0.85, "#DDF1DE", "#9FCFA3", "#5B9161", "Layer 3 — Services & Simulation",
         "planner, plan_executor, telemetry, CAN/SOME/IP, ingestion"),
        (3.05, 0.85, "#FFF0D9", "#EBC58A", "#B9853F", "Layer 2 — API Gateway",
         "FastAPI app.py, 19 endpoints, Pydantic validation, CORS"),
        (4.6, 0.8, "#F2E4F7", "#C9A6DA", "#8B5BA6", "Layer 1 — Presentation",
         "React 19 SPA, 8 components, 4 views (chat, data, sim, CAN)"),
    ]
    for z0, h, ct, cf, cs, t, s in slabs:
        slab(0, 0, 7.5, 5.5, z0, h, ct, cf, cs)
        lab(z0 + h + 0.18, t, s)

    ax.text(7.8, 11.9, "Three-Dimensional Layered View of the VehicleGPT System Design",
            ha="center", fontsize=11.8, fontweight="bold")
    ax.text(7.8, -0.9, "Schematic isometric view (not to physical scale). Base 7.5 × 5.5 units; total height ≈ 6.2 units.",
            ha="center", fontsize=7.8, style="italic", color="#333")
    fig.tight_layout(pad=0.2)
    fig.savefig(OUT / "fig_iso_layers.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    pipeline()
    schema()
    can_frame()
    iso_slabs()
    print("Figures written to", OUT)
