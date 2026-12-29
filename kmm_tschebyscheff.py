"""Gegenprobe für den Fachteil: eine nichtlineare Gewichtung (Tschebyscheff).

Je Gewicht w eine Tabelle mit Vektoren (−Restschritte, Wert). Gewählt wird die Richtung, deren ganze Fahrt (schon verbrauchte plus restliche
Schritte) den kleinsten gewichteten größten Abstand zum Idealpunkt hat (ein Schritt, größter Wert). Die verbrauchte Zeit gehört deshalb zum
Zustand; jede Erfahrung ändert alle Zeitschichten. Der größte Stationswert wird geschenkt."""

import numpy as np

import kmm_constants as C
from kmm_scenario import Lager


class Tschebyscheff:
    def __init__(self, env: Lager, n: int = C.N_PREISE):
        self.env = env
        self.w = (np.arange(n) + 0.5) / n
        self.schichten = 2 * env.k + 2
        self.q = np.zeros((n, env.n, self.schichten, 4, 2))
        self.q[..., 0] = -float(C.T_MAX)
        self.vmax, self.spanne = max(env.v), 2 * env.k - 1

    def _wahl(self, q, verbraucht, w):
        dz = (-1 - (q[..., 0] - verbraucht)) / self.spanne
        dx = (self.vmax - q[..., 1]) / self.vmax
        return np.argmin(np.maximum(w * dx, (1 - w) * dz) + 0.001 * (dx + dz), axis=-1)

    def lerne(self, s: int, a: int) -> None:
        env = self.env
        s2 = int(env.nxt[s, a])
        ziel = np.zeros((len(self.w), self.schichten, 2))
        ziel[..., 0], ziel[..., 1] = -1, env.wert[s, a]
        if s2 not in env.term:
            danach = np.minimum(np.arange(self.schichten) + 1, self.schichten - 1)
            q = self.q[:, s2][:, danach]                                        # [Gewicht, Schicht, Richtung, 2]
            a2 = self._wahl(q, (np.arange(self.schichten) + 1)[None, :, None], self.w[:, None, None])
            ziel += np.take_along_axis(q, a2[:, :, None, None], axis=2)[:, :, 0]
        self.q[:, s, :, a] = ziel

    def gefunden(self) -> set[int]:
        env, out = self.env, set()
        n = len(self.w)
        s = np.full(n, env.start)
        offen = np.arange(n)
        for t in range(C.T_MAX):
            schicht = min(t, self.schichten - 1)
            a = self._wahl(self.q[offen, s[offen], schicht], t, self.w[offen, None])
            s[offen] = env.nxt[s[offen], a]
            da = env.ziel[s[offen]] >= 0
            out |= {int(i) for i in env.ziel[s[offen[da]]] if t + 1 == 2 * i + 1}
            offen = offen[~da]
            if not len(offen):
                break
        return out
