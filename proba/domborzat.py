"""Domborzatból számolt képek: magasság + anyag -> fény, vetett árnyék, takarás -> 16 színű, rácsozott kép.

A vászon képpontonként SS x SS részletre van osztva; a koordináták képpontban értendők. A zaj 64 képpontonként
ismétlődik, így az azonos elemekből azonos csempék lesznek."""
import numpy as np
from scipy import ndimage as nd

SS = 4
T = 8
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])
# anyag: (színek sötéttől világosig, a hozzájuk tartozó fényesség)
ANYAG = {
    "ko": ((0, 4, 6, 7, 15), (.08, .36, .72, 1.05, 1.4)),
    "acel": ((0, 1, 3, 7, 15), (.06, .30, .58, .92, 1.25)),
    "burok": ((0, 1, 3, 7, 15), (.04, .22, .42, .70, 1.08)),
    "sotet": ((0, 1, 3, 7), (.12, .48, .82, 1.15)),
    "rozsda": ((0, 4, 6, 7, 15), (.05, .30, .62, .98, 1.2)),
    "uveg": ((0, 1, 9, 11, 15), (.05, .28, .55, .85, 1.1)),
    "osi": ((0, 1, 5, 7, 15), (.05, .28, .58, 1.0, 1.3)),
    "sarga": ((0, 6, 14, 15), (.05, .38, .75, 1.1)),
    "piros": ((0, 4, 12, 15), (.05, .35, .75, 1.15)),
    "hajo": ((1, 3, 7, 15), (.10, .30, .52, .80)),            # a Wisp sötétben is jól látszódjon
    "fekete": ((0, 1), (.4, 1.3)),
}
NEVEK = list(ANYAG)


def zaj(mag, per=64, okt=5, alap=4, g=.55):
    """per képpontonként ismétlődő, több léptékű zaj -1..1"""
    r = np.random.RandomState(mag)
    n = per * SS
    ki = np.zeros((n, n))
    for o in range(okt):
        k = alap * 2 ** o
        if k > n // 2:
            break
        a = r.uniform(-1, 1, (k, k))
        ki += nd.zoom(np.pad(a, 3, mode="wrap"), n / k, order=3, mode="grid-wrap", grid_mode=True)[3 * n // k:3 * n // k + n, 3 * n // k:3 * n // k + n] * g ** o
    return ki / np.abs(ki).max()


class Vaszon:
    def __init__(self, w, h, z=0., anyag="ko"):
        self.w, self.h = w, h
        self.Y, self.X = np.mgrid[:h * SS, :w * SS].astype(np.float32) / SS + .5 / SS
        self.z = np.full(self.X.shape, z, np.float32)
        self.m = np.full(self.X.shape, NEVEK.index(anyag), np.uint8)
        self.a = np.ones(self.X.shape, np.float32)      # a felület saját világossága
        self.e = np.full((h, w), 255, np.uint8)         # kész színű képpont (lámpa, jel)
        self.lyuk = np.zeros(self.X.shape, bool)

    def csempez(self, a):
        n = a.shape[0]
        return np.tile(a, (self.z.shape[0] // n + 1, self.z.shape[1] // n + 1))[:self.z.shape[0], :self.z.shape[1]]

    def resz(self, x, y, w, h, r=2):
        """a téglalap környéke: szelet és helyi koordináták"""
        s = (slice(max(0, int((y - r) * SS)), max(0, int((y + h + r) * SS))), slice(max(0, int((x - r) * SS)), max(0, int((x + w + r) * SS))))
        return s, self.X[s] - x, self.Y[s] - y

    def _tesz(self, s, be, z, anyag, a=1.):
        self.z[s] = np.where(be, z, self.z[s])
        if anyag:
            self.m[s] = np.where(be, NEVEK.index(anyag), self.m[s])
            self.a[s] = np.where(be, a, self.a[s])
        self.lyuk[s] &= ~be

    def doboz(self, x, y, w, h, z, anyag="acel", el=1.5, a=1., rel=False, sarok=0):
        s, X, Y = self.resz(x, y, w, h)
        d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y))
        if sarok:
            d = np.minimum(d, (np.minimum(X, w - X) + np.minimum(Y, h - Y) - sarok) * .7)
        be = d > 0
        zz = z - np.clip(el - d, 0, None) * .8
        self._tesz(s, be, self.z[s] + zz if rel else zz, anyag, a)

    def verem(self, x, y, w, h, mely, anyag=None, a=1.):
        """bemélyedés a mostani felületbe"""
        s, X, Y = self.resz(x, y, w, h)
        be = (X > 0) & (X < w) & (Y > 0) & (Y < h)
        self._tesz(s, be, self.z[s] - mely, anyag, a)

    def cso(self, x, y, hossz, r, z, fugg=False, anyag="acel", karima=16, a=1.):
        w, h = (2 * r, hossz) if fugg else (hossz, 2 * r)
        s, X, Y = self.resz(x, y, w, h, 3)
        k, l = (X, Y) if fugg else (Y, X)
        d = np.abs(k - r)
        be = (d < r) & (l > 0) & (l < hossz)
        self._tesz(s, be, z + np.sqrt(np.clip(r * r - d * d, 0, None)), anyag, a)
        if karima:
            q = (l + karima / 2) % karima
            be = (d < r + 1) & (np.abs(q - karima / 2) < 1.5) & (l > 0) & (l < hossz)
            self._tesz(s, be, z + np.sqrt(np.clip((r + 1.2) ** 2 - d * d, 0, None)), anyag, a * 1.1)

    def kor(self, x, y, r, z, alak="lap", anyag="acel", vast=3, a=1., el=1.5):
        s, X, Y = self.resz(x - r, y - r, 2 * r, 2 * r)
        t = np.hypot(X - r, Y - r)
        be = t < r
        if alak == "gomb":
            zz = z + np.sqrt(np.clip(r * r - t * t, 0, None)) * vast
        elif alak == "gyuru":
            be &= t > r - vast
            zz = z + np.sqrt(np.clip((vast / 2) ** 2 - (t - r + vast / 2) ** 2, 0, None))
        elif alak == "kup":
            zz = z + (r - t) * vast
        elif alak == "godor":
            zz = self.z[s] - vast
        else:
            zz = z - np.clip(el - (r - t), 0, None) * .8
        self._tesz(s, be, zz, anyag, a)
        return s, t, X - r, Y - r

    def lampa(self, x, y, w, h, szin):
        self.e[y:y + h, x:x + w] = szin

    def szegecs(self, x, y):
        self.kor(x, y, 1.1, float(self.z[int(y * SS), int(x * SS)]) + .9, "lap", None, el=.4)

    def kep(self, L=(-.62, -.62, .85), kor=.30, arny=True, ero=.75, arnyhossz=22, szeles=1):
        """-> h x w/szeles színkód; T, ahol lyuk van"""
        z = self.z
        L = np.array(L) / np.linalg.norm(L)
        gy, gx = np.gradient(z, 1 / SS)
        n = 1 / np.sqrt(gx * gx + gy * gy + 1)
        dif = np.clip((-gx * L[0] - gy * L[1] + L[2]) * n, 0, None)
        H = np.array((L[0], L[1], L[2] + 1)) / np.linalg.norm((L[0], L[1], L[2] + 1))
        feny = np.clip((-gx * H[0] - gy * H[1] + H[2]) * n, 0, None) ** 24
        nap = np.ones_like(z)
        if arny:
            lej = L[2] / np.hypot(L[0], L[1])
            for i in range(1, arnyhossz * SS // 2):
                t = i * 2 / SS
                dx, dy = int(round(L[0] / np.hypot(L[0], L[1]) * t * SS)), int(round(L[1] / np.hypot(L[0], L[1]) * t * SS))
                nap = np.minimum(nap, 1 - np.clip((np.roll(z, (-dy, -dx), (0, 1)) - (z + t * lej)) * 1.2, 0, 1))
        zc = np.where(self.lyuk, -30, z)
        ao = np.clip(1 - np.clip(nd.gaussian_filter(zc, 2.2 * SS) - z, 0, None) * .11, .35, 1)
        femes = np.isin(self.m, [NEVEK.index(q) for q in ("acel", "burok", "hajo", "uveg", "osi", "sarga", "piros")])
        v = (kor * ao + (1 - kor) * 1.15 * dif * nap * (.4 + .6 * ao)) * self.a + feny * nap * np.where(femes, .55, .0)
        w, sx = self.w // szeles, SS * szeles
        k = lambda q: q.reshape(self.h, SS, w, sx).mean((1, 3))  # noqa: E731
        v = k(v)
        v = v + (v - nd.gaussian_filter(v, 1)) * .55              # élesítés
        m = self.m[SS // 2::SS, sx // 2::sx]
        kuszob = (B4[np.mgrid[:self.h, :w][0] % 4, np.mgrid[:self.h, :w][1] % 4] + .5) / 16
        kuszob = .5 + (kuszob - .5) * ero
        ki = np.zeros((self.h, w), np.uint8)
        for i, nev in enumerate(NEVEK):
            sz, p = ANYAG[nev]
            q = np.interp(v, p, np.arange(len(p)))
            j = np.clip(np.floor(q) + ((q % 1) > kuszob), 0, len(p) - 1).astype(int)
            ki = np.where(m == i, np.array(sz)[j], ki)
        ki = np.where(self.e[:, ::szeles] != 255, self.e[:, ::szeles], ki)
        ki[k(self.lyuk.astype(float)) > .5] = T
        return ki.astype(np.uint8)


# éjszaka: ugyanaz a kép, sötét, kék; a lámpák megmaradnak, az ősi jel (13) eltűnik
EJ = np.array([0, 0, 2, 1, 0, 1, 1, 3, 8, 1, 10, 3, 12, 0, 14, 7], np.uint8)
EJ_FELHO = np.array([0, 1, 2, 1, 0, 5, 1, 3, 8, 1, 10, 3, 12, 5, 14, 13], np.uint8)     # a felhő éjjel is dereng
RGB = np.array([[(c >> 2 & 1) * (255 if c & 8 else 170), (c >> 1 & 1) * (255 if c & 8 else 170), (c & 1) * (255 if c & 8 else 170)]
                for c in range(16)], np.uint8)
