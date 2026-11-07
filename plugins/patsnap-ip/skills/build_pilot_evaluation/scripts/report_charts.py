"""Deterministic charts from attributed plugin requests. Requires Pillow."""

import io
import math
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


STATUSES = {
    "success": ("Success", "#187B68"),
    "failed": ("Failed", "#BD4D43"),
    "cancelled": ("Cancelled", "#A96C13"),
    "pending": ("Pending", "#3D6FA4"),
    "unknown": ("Unknown", "#747D8C"),
}
BUSINESS_STATUSES = {
    "queued": "Queued", "running": "Running", "complete": "Complete", "partial": "Partial",
    "failed": "Failed", "unknown": "Unknown", "not_applicable": "Not applicable",
}
ADOPTION_STATUSES = {
    "adopted": "Adopted", "partial": "Partially adopted", "not_adopted": "Not adopted",
    "pending": "Pending adoption", "unknown": "Unknown", "not_applicable": "Not applicable",
}


def validate_chart_data(data, allowed_servers):
    if not isinstance(data, dict) or set(data) != {"coverage", "reason", "calls"}:
        raise ValueError("chart_data requires coverage, reason, and calls")
    if not isinstance(data["coverage"], str) or data["coverage"] not in {"complete", "partial", "unknown"}:
        raise ValueError("chart_data.coverage must be complete, partial, or unknown")
    if data["reason"] is not None and not isinstance(data["reason"], str):
        raise ValueError("chart_data.reason must be text or null")
    if data["coverage"] != "complete" and not (data["reason"] or "").strip():
        raise ValueError("Partial or unknown coverage requires a reason")
    if not isinstance(data["calls"], list):
        raise ValueError("chart_data.calls must be a list")
    seen = set()
    for call in data["calls"]:
        fields = {"id", "server", "tool", "status", "duration_seconds", "operation", "time",
                  "business_status", "adoption", "result_summary", "evidence"}
        if not isinstance(call, dict) or set(call) != fields:
            raise ValueError(f"Each call requires: {', '.join(sorted(fields))}")
        for field in ("id", "server", "tool"):
            if not isinstance(call[field], str) or not call[field].strip() or any(ord(c) < 32 for c in call[field]):
                raise ValueError(f"Invalid chart call {field}")
        if call["id"] in seen:
            raise ValueError(f"Duplicate chart call id: {call['id']}")
        seen.add(call["id"])
        if call["server"] not in allowed_servers:
            raise ValueError(f"Chart source is outside this plugin: {call['server']}")
        if not isinstance(call["status"], str) or call["status"] not in STATUSES:
            raise ValueError(f"Invalid execution status: {call['status']}")
        for key, allowed in (("business_status", BUSINESS_STATUSES), ("adoption", ADOPTION_STATUSES)):
            if not isinstance(call[key], str) or call[key] not in allowed:
                raise ValueError(f"Invalid {key}: {call[key]}")
        for key in ("operation", "time", "result_summary", "evidence"):
            value = call[key]
            if not isinstance(value, str) or not value.strip() or any(
                ord(c) < 32 and c not in "\n\t\r" or 0xD800 <= ord(c) <= 0xDFFF
                or ord(c) in (0xFFFE, 0xFFFF) for c in value
            ):
                raise ValueError(f"Invalid call {key}")
        duration = call["duration_seconds"]
        if duration is not None and (
            isinstance(duration, bool) or not isinstance(duration, (int, float))
            or not math.isfinite(duration) or duration < 0
        ):
            raise ValueError("duration_seconds must be a finite nonnegative number or null")


def summarize(data):
    """Call once after validation. Unknown durations never become measured zeroes."""
    groups = defaultdict(lambda: {"count": 0, "known": 0, "seconds": 0.0, "statuses": Counter()})
    statuses = Counter()
    for call in data["calls"]:
        group = groups[(call["server"], call["tool"])]
        group["count"] += 1
        group["statuses"][call["status"]] += 1
        statuses[call["status"]] += 1
        if call["duration_seconds"] is not None:
            group["known"] += 1
            group["seconds"] += call["duration_seconds"]
    return {
        "count": len(data["calls"]),
        "statuses": {key: statuses[key] for key in STATUSES},
        "known": sum(group["known"] for group in groups.values()),
        "seconds": sum(group["seconds"] for group in groups.values()),
        "tools": [{"label": f"{server} / {tool}", **group} for (server, tool), group in sorted(groups.items())],
    }


def select_rows(rows, metric, limit=6):
    ordered = sorted(rows, key=lambda row: (-row[metric], row["label"]))
    if len(ordered) <= limit:
        return ordered
    tail = ordered[limit:]
    return ordered[:limit] + [{
        "label": f"Other {len(tail)} tools combined",
        **{key: sum(row[key] for row in tail) for key in ("count", "known", "seconds")},
    }]


def load_font(size, custom_path=None):
    candidates = [custom_path] if custom_path else [
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            try:
                font = ImageFont.truetype(str(candidate), size)
                # Confirm basic Latin glyphs; a custom font can support other output languages.
                if len({(font.getmask(c).size, bytes(font.getmask(c))) for c in "Ab1Wm"}) == 5:
                    return font
            except (OSError, ValueError):
                continue
    raise ValueError("No usable report font found; supply --chart-font for both document and charts")


def number(value):
    return f"{value:.4g}" if value else "0"


def render_dashboard(data, font_path=None):
    """Return an embedded PNG, not external media or a screenshot of a table."""
    facts = summarize(data)
    counts = select_rows(facts["tools"], "count")
    durations = select_rows(facts["tools"], "seconds")
    width = 1600
    row_height = 78
    count_y = 305
    height = count_y + 140 + max(len(counts), len(durations)) * row_height
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    fonts = {size: load_font(round(size * 1.15), font_path) for size in (21, 23, 25, 29, 42)}

    def text(x, y, value, size=25, color="#192638"):
        draw.text((x, y), value, font=fonts[size], fill=color)

    partial = data["coverage"] != "complete"
    text(35, 8, "Observed plugin requests" if partial else "Total plugin requests", 23)
    text(35, 43, str(facts["count"]), 42)
    text(535, 8, "Request status", 23)
    text(535, 50, f"OK {facts['statuses']['success']}  /  Failed {facts['statuses']['failed']}", 29)
    text(1080, 8, "Known cumulative time", 23)
    text(1080, 43, f"{number(facts['seconds'])} s" if facts["known"] else "Unknown", 42)
    text(1080, 115, f"Timing coverage {facts['known']}/{facts['count']}", 21, "#536174")

    text(35, 150, "Request status distribution", 29)
    x = 35
    for key, (_, color) in STATUSES.items():
        count = facts["statuses"][key]
        if count:
            end = x + (width - 70) * count / facts["count"]
            draw.rectangle((x, 198, end, 222), fill=color)
            x = end
    for index, (key, (label, color)) in enumerate(STATUSES.items()):
        x = 35 + index * 308
        draw.rectangle((x, 245, x + 16, 261), fill=color)
        text(x + 26, 237, f"{label} {facts['statuses'][key]}", 23)

    # The short codes keep long tool names out of narrow chart labels. The full
    # mapping is written as normal, accessible Word text directly below the image.
    code_map = {row["label"]: f"G{index + 1:02d}" for index, row in enumerate(facts["tools"])}

    def bars(rows, origin, title, metric, color):
        y = count_y
        text(origin, y, title, 29)
        maximum = max((row[metric] for row in rows), default=0)
        if metric == "count":
            step = max(1, math.ceil(maximum / 4))
        else:
            step = maximum / 4 if maximum else 1
        upper = step * 4
        left, right = origin + 110, origin + 530
        start = y + 95
        ticks = list(range(5))
        # Thin labels when small/large values need scientific notation or many
        # decimal places. Keep the zero origin and full-scale endpoint visible.
        for candidates in (ticks, [0, 2, 4], [0, 4]):
            bounds = []
            for tick in candidates:
                x = left + (right - left) * tick / 4
                label_width = draw.textlength(number(step * tick), font=fonts[21])
                bounds.append((x - label_width / 2, x + label_width / 2))
            ticks = candidates
            if all(a[1] + 14 <= b[0] for a, b in zip(bounds, bounds[1:])):
                break
        for tick in range(5):
            x = left + (right - left) * tick / 4
            if tick in ticks:
                label = number(step * tick)
                label_width = draw.textlength(label, font=fonts[21])
                text(x - label_width / 2, y + 54, label, 21, "#536174")
            draw.line((x, start - 6, x, start + len(rows) * row_height - 15), fill="#E3E8EE", width=2)
        for index, row in enumerate(rows):
            top = start + index * row_height
            label = code_map.get(row["label"], "Other")
            text(origin, top, label, 25)
            unknown = metric == "seconds" and row["known"] == 0
            if unknown:
                text(left, top, "Unknown", 25, "#747D8C")
            else:
                length = (right - left) * row[metric] / upper
                if length:
                    draw.rectangle((left, top + 5, left + length, top + 32), fill=color)
                else:
                    draw.line((left, top + 5, left, top + 32), fill=color, width=3)
            label = (f"{row['count']} calls" if metric == "count" else
                     "Unknown" if unknown else number(row['seconds']) + " s")
            text(origin + 555, top, label, 23)
            if metric == "seconds":
                text(origin + 555, top + 36, f"{row['known']}/{row['count']} timed", 21, "#536174")

    bars(counts, 35, "Calls by tool", "count", "#3A71AE")
    bars(durations, 835, "Known cumulative time  s", "seconds", "#358576")
    if partial:
        text(35, height - 38, "Partial records; not the complete session", 21, "#536174")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", dpi=(220, 220))
    buffer.seek(0)
    # List only codes used by the displayed bars. Omitted tools remain in the
    # complete Word table; the aggregate bars preserve their counts and seconds.
    shown = {row["label"] for row in counts + durations if row["label"] in code_map}
    mapping = [f"{code_map[row['label']]}  {row['label']}" for row in facts["tools"] if row["label"] in shown]
    return buffer, mapping
