"""Plotly-Abbildungen; alle Achsen fest, damit die Seite auf dem Telefon nicht am Diagramm hängen bleibt."""

import plotly.graph_objects as go

import kmm_constants as C


def _rahmen(fig: go.Figure, x_titel: str, y_titel: str, hoehe: int = 420) -> go.Figure:
    fig.update_layout(height=hoehe, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
    fig.update_xaxes(title_text=x_titel, fixedrange=True)
    fig.update_yaxes(title_text=y_titel, fixedrange=True)
    return fig


def _punkte(name, idx, v, t, **marker):
    return go.Scatter(x=[t[i] for i in idx], y=[v[i] for i in idx], mode="markers", name=name, marker=marker,
                      customdata=[i + 1 for i in idx], hovertemplate="Station %{customdata}: %{x} Schritte, Wert %{y}<extra></extra>")


def bild_front(v: list, t: list, ecken: list, mengen=frozenset(), gewichte=frozenset()) -> go.Figure:
    """Stationen als Punkte (Schritte, Wert), Hülle gestrichelt; Gewichte = gefüllter Punkt, Mengen = Ring darum."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[t[i] for i in ecken], y=[v[i] for i in ecken], mode="lines", name="Hülle über die Ecken",
                             line=dict(color=C.COLOR_ECKE, dash="dash"), hoverinfo="skip"))
    alle = range(len(v))
    fig.add_trace(_punkte("Station", list(alle), v, t, size=8, color=C.COLOR_FEHLT))
    fig.add_trace(_punkte("von Gewichten gefunden", sorted(gewichte), v, t, size=13, color=C.COLOR_GEWICHT))
    fig.add_trace(_punkte("von Mengen gefunden", sorted(mengen), v, t, size=23, color=C.COLOR_MENGE, symbol="circle-open",
                          line=dict(width=3)))
    fig.update_xaxes(range=[0, t[-1] + 1])
    fig.update_yaxes(range=[-5, max(v) * 1.12])
    return _rahmen(fig, "Schritte bis zur Station (weniger ist besser)", "Wert der Station (mehr ist besser)")


def bild_kurve(marken: list, mengen: list, gewichte: list, n_ecken: int, k: int, stand: int) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=marken, y=mengen, mode="lines", name="Mengen", line=dict(color=C.COLOR_MENGE, width=3)))
    fig.add_trace(go.Scatter(x=marken, y=gewichte, mode="lines", name="Gewichte", line=dict(color=C.COLOR_GEWICHT, width=3)))
    fig.add_trace(go.Scatter(x=[marken[0], marken[-1]], y=[n_ecken, n_ecken], mode="lines", name="Zahl der Ecken",
                             line=dict(color=C.COLOR_ECKE, dash="dash")))
    fig.add_vline(x=stand, line=dict(color=C.COLOR_ECKE, width=1, dash="dot"))
    fig.update_yaxes(range=[0, k + 0.5], dtick=1)
    fig.update_xaxes(range=[0, marken[-1]])
    return _rahmen(fig, "Lernschritte", "gefundene Stationen", 320)


def bild_preis(v: list, t: list, ecken: list, preis: float, station: int, dauer: int) -> go.Figure:
    """Die Gerade „Wert = Nutzen + Preis · Schritte“ durch die gelieferte Station: kein Punkt darüber heißt, besser geht es nicht."""
    fig = bild_front(v, t, ecken)
    if station >= 0:
        nutzen = v[station] - preis * dauer
        fig.add_trace(go.Scatter(x=[0, t[-1] + 1], y=[nutzen, nutzen + preis * (t[-1] + 1)], mode="lines", name="gleicher Nutzen",
                                 line=dict(color=C.COLOR_PREIS, width=2), hoverinfo="skip"))
        fig.add_trace(_punkte("gelieferte Station", [station], v, t, size=18, color=C.COLOR_PREIS, symbol="diamond"))
    return fig


def bild_mischung(v: list, t: list, ecken: list, i: int, a: int, b: int, wert: float) -> go.Figure:
    fig = bild_front(v, t, ecken)
    fig.add_trace(go.Scatter(x=[t[a], t[b]], y=[v[a], v[b]], mode="lines", name="abwechselnd", line=dict(color=C.COLOR_PREIS, width=3),
                             hoverinfo="skip"))
    fig.add_trace(_punkte("gewählte Station", [i], v, t, size=16, color=C.COLOR_PREIS, symbol="x"))
    fig.add_trace(go.Scatter(x=[t[i]], y=[wert], mode="markers", name="Mittel der Mischung",
                             marker=dict(size=16, color=C.COLOR_PREIS, symbol="star"), hovertemplate="Mittel: %{y:.1f}<extra></extra>"))
    return fig
