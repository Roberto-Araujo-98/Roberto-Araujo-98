"""Dibuja las contribuciones de los últimos 31 días en un SVG.

Uso: GITHUB_TOKEN=... python activity_graph.py <usuario> <salida.svg>
"""
import json
import os
import sys
import urllib.request
from datetime import date
from pathlib import Path

DIAS = 31
MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
QUERY = """query($u: String!) { user(login: $u) { contributionsCollection {
  contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }"""


def obtener(usuario, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": usuario}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "activity-graph"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        datos = json.load(r)
    if datos.get("errors"):
        sys.exit(f"GitHub respondió con error: {datos['errors']}")
    semanas = datos["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for s in semanas for d in s["contributionDays"]]


def dibujar(dias):
    dias = dias[-DIAS:]
    ancho, alto, izq, der, arriba, abajo = 850, 280, 50, 25, 60, 235
    paso = max(1, -(-max(n for _, n in dias) // 4))  # 4 divisiones enteras
    tope = paso * 4
    x = lambda i: izq + i * (ancho - izq - der) / (len(dias) - 1)
    y = lambda n: abajo - n * (abajo - arriba) / tope
    puntos = [(round(x(i), 1), round(y(n), 1)) for i, (_, n) in enumerate(dias)]
    linea = " ".join(f"{a},{b}" for a, b in puntos)

    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" role="img" '
        'font-family="Segoe UI, Ubuntu, sans-serif" font-size="13" fill="#8b949e">',
        "<title>Contribuciones en GitHub de los últimos 31 días</title>",
        f'<rect width="{ancho}" height="{alto}" rx="6" fill="#0d1117"/>',
        f'<text x="{ancho / 2}" y="32" text-anchor="middle" font-size="18" font-weight="600" '
        'fill="#ffffff">Contribuciones · Contributions · Вклад</text>',
    ]
    for n in range(0, tope + 1, paso):
        s.append(f'<path d="M{izq} {y(n):.1f}H{ancho - der}" stroke="#1f2933"/>'
                 f'<text x="{izq - 10}" y="{y(n) + 4:.1f}" text-anchor="end">{n}</text>')
    s.append(f'<polygon points="{izq},{abajo} {linea} {ancho - der},{abajo}" fill="#00d2ff" fill-opacity=".15"/>')
    s.append(f'<polyline points="{linea}" fill="none" stroke="#00d2ff" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, ((dia, n), (a, b)) in enumerate(zip(dias, puntos)):
        s.append(f'<circle cx="{a}" cy="{b}" r="3.5" fill="#00FF99"><title>{dia}: {n}</title></circle>')
        if i % 5 == 0:
            f = date.fromisoformat(dia)
            s.append(f'<text x="{a}" y="{abajo + 24}" text-anchor="middle">{f.day} {MESES[f.month - 1]}</text>')
    return "\n".join(s + ["</svg>"])


if __name__ == "__main__":
    usuario, salida = sys.argv[1], Path(sys.argv[2])
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(dibujar(obtener(usuario, os.environ["GITHUB_TOKEN"])), encoding="utf-8")
