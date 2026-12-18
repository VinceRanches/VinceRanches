"""Build the README's pictures. Change the text below, then run from the repo root:

uv run --no-project --with fonttools --with uharfbuzz python scripts/build_assets.py
"""

import math
import random
from dataclasses import dataclass
from pathlib import Path

from svg_kit import ACCENT, BOLD, INK, MONO, MUTED, card, chips, paragraph, text

ASSETS = Path(__file__).parent.parent / "assets"
WIDE = 846
NARROW = 390

NAME = "Vince Ranches"
ROLE = "Freelance software developer and AI engineer"
PLACE = "Athens, Greece"


@dataclass(frozen=True)
class Area:
    """One part of the stack: an arm of the galaxy and a row of the stack card."""

    name: str
    color: str
    tools: tuple[str, ...]


AREAS = (
    Area(
        name="AI",
        color="#ff8a4c",
        tools=("RAG", "LLMs", "AI agents", "MCP", "OpenAI", "Claude", "PyTorch", "TensorFlow"),
    ),
    Area(
        name="Backend",
        color="#4da3ff",
        tools=("Python", "FastAPI", "Pydantic", "SQLAlchemy", "PHP", "Laravel"),
    ),
    Area(
        name="Data",
        color="#34d9b8",
        tools=("PostgreSQL", "MySQL", "MariaDB", "Qdrant", "Supabase"),
    ),
    Area(
        name="Frontend",
        color="#b57bff",
        tools=("TypeScript", "React", "Next.js", "Inertia.js", "Tailwind"),
    ),
    Area(
        name="Tools",
        color="#f5cf57",
        tools=("Docker", "GitHub Actions", "Linux", "Playwright", "pytest"),
    ),
)


@dataclass(frozen=True)
class Project:
    """One project card. `art` names the drawing on its right side."""

    name: str
    description: str
    tools: tuple[str, ...]
    art: str


PROJECTS = (
    Project(
        name="diploma-app",
        description=(
            "Offline Android app for the Greek driving theory exam, "
            "with mock exams, lessons and progress tracking."
        ),
        tools=("React", "TypeScript", "Capacitor"),
        art="languages",
    ),
    Project(
        name="flag-guesser",
        description=(
            "Flag quiz for Android with all 195 flags, " "written in Rust with no Java or Kotlin."
        ),
        tools=("Rust", "OpenGL ES", "tiny-skia"),
        art="flags",
    ),
    Project(
        name="NCSR-DL",
        description=("Urban sound classification with CNNs. Two-person course project, 2024."),
        tools=("TensorFlow", "Keras", "librosa"),
        art="spectrogram",
    ),
)
# Three-stripe flags for the flag-guesser card: "v" has upright stripes, "h" lying ones.
FLAGS = (
    ("v", "#0055a4", "#ffffff", "#ef4135"),  # France
    ("h", "#000000", "#dd0000", "#ffce00"),  # Germany
    ("v", "#009246", "#ffffff", "#ce2b37"),  # Italy
    ("h", "#0072ce", "#000000", "#ffffff"),  # Estonia
    ("h", "#ae1c28", "#ffffff", "#21468b"),  # Netherlands
    ("v", "#169b62", "#ffffff", "#ff883e"),  # Ireland
    ("h", "#fdb913", "#006a44", "#c1272d"),  # Lithuania
    ("v", "#002b7f", "#fcd116", "#ce1126"),  # Romania
    ("v", "#000000", "#fdda24", "#ef3340"),  # Belgium
    ("h", "#ffffff", "#00966e", "#d62612"),  # Bulgaria
    ("h", "#c8102e", "#ffffff", "#c8102e"),  # Austria
    ("h", "#cd2a3e", "#ffffff", "#436f4d"),  # Hungary
)
# diploma-app's code per language, from GitHub's languages API on 2026-12-18.
PROJECT_LANGUAGES = (
    ("TypeScript", 66, "#a3abff"),
    ("CSS", 18, "#6672e0"),
    ("JavaScript", 16, "#414ca6"),
)

CONTACTS = (
    ("linkedin", "LinkedIn", "in/vince-ranches"),
    ("email", "Email", "vrrsoftwaredev@gmail.com"),
)

SECONDS_PER_TURN = 120
MOTION = (
    f".spin{{animation:spin {SECONDS_PER_TURN}s linear infinite}}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".twinkle{animation:twinkle 5s ease-in-out infinite}"
    "@keyframes twinkle{50%{opacity:.25}}"
    "@media (prefers-reduced-motion:reduce){.spin,.twinkle{animation:none}}"
)


def dot(
    x: float,
    y: float,
    radius: float,
    fill: str,
    opacity: float = 1,
) -> str:
    place = f'cx="{x:.1f}" cy="{y:.1f}" r="{radius:.1f}"'
    return f'<circle {place} fill="{fill}" opacity="{opacity:.2f}"/>'


def background_stars(
    width: int,
    height: int,
    left: float,
    top: float,
) -> str:
    """Far stars, right of `left` and below `top` so none sits behind the text."""
    rng = random.Random(7)
    stars = []
    for index in range(60):
        star = dot(
            x=rng.uniform(left, width - 8),
            y=rng.uniform(top, height - 8),
            radius=rng.uniform(0.4, 1.1),
            fill="#cfd6ff",
            opacity=rng.uniform(0.25, 0.7),
        )
        delay = rng.uniform(0, 5)
        stars.append(
            f'<g class="twinkle" style="animation-delay:-{delay:.1f}s">{star}</g>'
            if index % 4 == 0
            else star
        )
    return "".join(stars)


def spiral_arm(
    area: Area,
    start_angle: float,
    radius: float,
    rng: random.Random,
) -> str:
    """Stars along one spiral arm, denser and tighter near the centre."""
    stars = []
    for _ in range(170):
        progress = rng.random() ** 0.8
        distance = radius * (0.13 + 0.87 * progress)
        angle = start_angle + progress * 3.5 + rng.gauss(0, 0.2)
        distance += rng.gauss(0, radius * 0.04)
        stars.append(
            dot(
                x=distance * math.cos(angle),
                y=distance * math.sin(angle),
                radius=rng.choice((0.7, 0.8, 1.0, 1.0, 1.3, 1.3, 1.7, 2.3)),
                fill=area.color,
                opacity=rng.uniform(0.45, 1) * (1 - 0.35 * progress),
            )
        )
    return "".join(stars)


def galaxy(
    x: float,
    y: float,
    radius: float,
) -> str:
    """The tilted disc. Only the inner group turns, so the tilt stays the same."""
    rng = random.Random(21)
    arms = "".join(
        spiral_arm(
            area=area,
            start_angle=index * math.tau / len(AREAS),
            radius=radius,
            rng=rng,
        )
        for index, area in enumerate(AREAS)
    )
    core = (
        '<defs><radialGradient id="core"><stop stop-color="#fff"/>'
        '<stop offset=".12" stop-color="#dfe3ff" stop-opacity=".9"/>'
        '<stop offset=".4" stop-color="#7d88ff" stop-opacity=".35"/>'
        '<stop offset="1" stop-color="#7d88ff" stop-opacity="0"/></radialGradient></defs>'
        f'<circle r="{radius * 0.34:.1f}" fill="url(#core)"/>'
    )
    return (
        f'<g transform="translate({x} {y}) rotate(-16) scale(1 .56)">'
        f'<g class="spin">{arms}</g>{core}</g>'
    )


def legend(x: float, y: float) -> str:
    rows = []
    for index, area in enumerate(AREAS):
        baseline = y + index * 25
        rows.append(
            dot(
                x=x + 5,
                y=baseline - 5,
                radius=5,
                fill=area.color,
            )
        )
        rows.append(
            text(
                content=area.name,
                x=x + 20,
                y=baseline,
                size=16,
            )
        )
    return "".join(rows)


def hero_wide() -> str:
    height = 380
    body = "".join(
        (
            background_stars(
                width=WIDE,
                height=height,
                left=360,
                top=8,
            ),
            galaxy(
                x=588,
                y=196,
                radius=270,
            ),
            text(
                content=PLACE,
                x=36,
                y=58,
                size=15,
                face=MONO,
                fill=ACCENT,
            ),
            text(
                content=NAME,
                x=34,
                y=108,
                size=44,
                face=BOLD,
            ),
            text(
                content="Freelance software developer",
                x=36,
                y=144,
                size=19,
                fill=MUTED,
            ),
            text(
                content="and AI engineer",
                x=36,
                y=170,
                size=19,
                fill=MUTED,
            ),
            legend(x=36, y=246),
        )
    )
    return card(
        title=f"{NAME}. {ROLE}.",
        width=WIDE,
        height=height,
        body=body,
        style=MOTION,
    )


def hero_narrow() -> str:
    height = 410
    body = "".join(
        (
            background_stars(
                width=NARROW,
                height=height,
                left=8,
                top=160,
            ),
            galaxy(
                x=195,
                y=282,
                radius=178,
            ),
            text(
                content=PLACE,
                x=24,
                y=42,
                size=14,
                face=MONO,
                fill=ACCENT,
            ),
            text(
                content=NAME,
                x=23,
                y=86,
                size=40,
                face=BOLD,
            ),
            text(
                content="Freelance software developer",
                x=24,
                y=118,
                size=18,
                fill=MUTED,
            ),
            text(
                content="and AI engineer",
                x=24,
                y=143,
                size=18,
                fill=MUTED,
            ),
        )
    )
    return card(
        title=f"{NAME}. {ROLE}.",
        width=NARROW,
        height=height,
        body=body,
        style=MOTION,
    )


def language_ring(x: float, y: float) -> str:
    """A ring with each language's share, and the biggest one named in the middle."""
    radius, stroke = 52, 15
    gap = 1.2
    drawn = []
    start = 0.0
    for _, share, color in PROJECT_LANGUAGES:
        drawn.append(
            f'<circle cx="{x}" cy="{y}" r="{radius}" fill="none" stroke="{color}" '
            f'stroke-width="{stroke}" pathLength="100" '
            f'stroke-dasharray="{share - gap} {100 - share + gap}" '
            f'stroke-dashoffset="{-start}" transform="rotate(-90 {x} {y})"/>'
        )
        start += share
    share = PROJECT_LANGUAGES[0][1]
    drawn.append(
        text(
            content=f"{share}%",
            x=x,
            y=y + 8,
            size=23,
            face=BOLD,
            anchor="middle",
        )
    )
    return "".join(drawn)


def language_list(x: float, y: float) -> str:
    rows = []
    for index, (name, _, color) in enumerate(PROJECT_LANGUAGES):
        baseline = y + index * 25
        rows.append(
            dot(
                x=x + 5,
                y=baseline - 5,
                radius=5,
                fill=color,
            )
        )
        rows.append(
            text(
                content=name,
                x=x + 19,
                y=baseline,
                size=15,
            )
        )
    return "".join(rows)


def spectrogram(x: float, y: float) -> str:
    """A made-up sound as a grid of cells: three bursts, louder at the low notes."""
    columns, rows, step = 22, 10, 11
    left, top = x - columns * step / 2, y - rows * step / 2
    rng = random.Random(5)
    cells = []
    for column in range(columns):
        burst = max(math.exp(-((column - peak) ** 2) / 6) for peak in (3, 10, 17))
        for row in range(rows):
            level = burst * (0.25 + 0.75 * row / (rows - 1)) + rng.uniform(-0.12, 0.12)
            cells.append(
                f'<rect x="{left + column * step:.1f}" y="{top + row * step:.1f}" width="9" '
                f'height="9" rx="2" fill="{ACCENT}" opacity="{min(max(level, 0.08), 1):.2f}"/>'
            )
    return "".join(cells)


def flag_grid(x: float, y: float) -> str:
    """Twelve small flags in three rows, centred on x and y."""
    columns, width, height, gap = 4, 54, 36, 9
    rows = len(FLAGS) // columns
    left = x - (columns * (width + gap) - gap) / 2
    top = y - (rows * (height + gap) - gap) / 2
    drawn = [
        f'<defs><clipPath id="flag"><rect width="{width}" height="{height}" rx="5"/>'
        "</clipPath></defs>"
    ]
    for index, (direction, *colors) in enumerate(FLAGS):
        row, column = divmod(index, columns)
        across, down = (width / 3, 0) if direction == "v" else (0, height / 3)
        stripes = "".join(
            f'<rect x="{across * n:.2f}" y="{down * n:.2f}" width="{width}" height="{height}" '
            f'fill="{color}"/>'
            for n, color in enumerate(colors)
        )
        place = f"translate({left + column * (width + gap):.1f} {top + row * (height + gap):.1f})"
        drawn.append(
            f'<g transform="{place}"><g clip-path="url(#flag)">{stripes}</g>'
            f'<rect width="{width}" height="{height}" rx="5" fill="none" '
            'stroke="#fff" stroke-opacity=".28"/></g>'
        )
    return "".join(drawn)


def project_art(project: Project, y: float) -> str:
    if project.art == "flags":
        return flag_grid(x=672, y=y)
    if project.art == "spectrogram":
        return spectrogram(x=672, y=y)
    return language_ring(x=604, y=y) + language_list(x=690, y=y - 20)


def project_wide(project: Project) -> str:
    description, last_line = paragraph(
        content=project.description,
        x=36,
        y=96,
        size=18,
        max_width=490,
    )
    tools, bottom = chips(
        labels=project.tools,
        x=36,
        y=last_line + 24,
        max_width=450,
    )
    height = bottom + 32
    title = text(
        content=project.name,
        x=36,
        y=58,
        size=28,
        face=BOLD,
    )
    return card(
        title=f"{project.name}: {project.description}",
        width=WIDE,
        height=height,
        body=title + description + tools + project_art(project=project, y=height / 2),
    )


def project_narrow(project: Project) -> str:
    inner = NARROW - 48
    description, last_line = paragraph(
        content=project.description,
        x=24,
        y=82,
        size=17,
        max_width=inner,
    )
    tools, bottom = chips(
        labels=project.tools,
        x=24,
        y=last_line + 22,
        max_width=inner,
    )
    title = text(
        content=project.name,
        x=24,
        y=48,
        size=27,
        face=BOLD,
    )
    return card(
        title=f"{project.name}: {project.description}",
        width=NARROW,
        height=bottom + 26,
        body=title + description + tools,
    )


def stack_title() -> str:
    return "Stack. " + " ".join(f"{area.name}: {', '.join(area.tools)}." for area in AREAS)


def stack_wide() -> str:
    drawn = []
    y = 30.0
    for area in AREAS:
        tools, bottom = chips(
            labels=area.tools,
            x=160,
            y=y,
            max_width=WIDE - 194,
        )
        drawn.append(
            dot(
                x=42,
                y=y + 16,
                radius=6,
                fill=area.color,
            )
        )
        drawn.append(
            text(
                content=area.name,
                x=62,
                y=y + 22,
                size=19,
                face=BOLD,
            )
        )
        drawn.append(tools)
        y = bottom + 16
    return card(
        title=stack_title(),
        width=WIDE,
        height=y + 14,
        body="".join(drawn),
    )


def stack_narrow() -> str:
    drawn = []
    y = 24.0
    for area in AREAS:
        tools, bottom = chips(
            labels=area.tools,
            x=24,
            y=y + 30,
            max_width=NARROW - 48,
        )
        drawn.append(
            dot(
                x=30,
                y=y + 12,
                radius=6,
                fill=area.color,
            )
        )
        drawn.append(
            text(
                content=area.name,
                x=46,
                y=y + 18,
                size=18,
                face=BOLD,
            )
        )
        drawn.append(tools)
        y = bottom + 20
    return card(
        title=stack_title(),
        width=NARROW,
        height=y + 4,
        body="".join(drawn),
    )


def contact_button(label: str, value: str) -> str:
    width = 320
    body = "".join(
        (
            text(
                content=label,
                x=24,
                y=30,
                size=14,
                face=MONO,
                fill=ACCENT,
            ),
            text(
                content=value,
                x=24,
                y=54,
                size=19,
                face=BOLD,
                fill=INK,
            ),
        )
    )
    return card(
        title=f"{label}: {value}",
        width=width,
        height=74,
        body=body,
    )


def main() -> None:
    pictures = {
        "hero": hero_wide(),
        "hero-mobile": hero_narrow(),
        **{f"project-{item.name.lower()}": project_wide(project=item) for item in PROJECTS},
        **{
            f"project-{item.name.lower()}-mobile": project_narrow(project=item) for item in PROJECTS
        },
        "stack": stack_wide(),
        "stack-mobile": stack_narrow(),
        **{
            f"contact-{key}": contact_button(label=label, value=value)
            for key, label, value in CONTACTS
        },
    }
    ASSETS.mkdir(exist_ok=True)
    for name, svg in pictures.items():
        (ASSETS / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(f"{name}.svg {len(svg) / 1024:.0f} KB")


if __name__ == "__main__":
    main()
