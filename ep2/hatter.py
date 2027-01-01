"""A hátterek a 2dfx-nek: ugyanaz a jelenet, mint a TVC-n (proba/vilag*.py: hatter), de 96 helyett 384 képpont szélesen kiszámolva.
A domborzat eleve sokszoros felbontású, csak a végén lesz belőle kép; itt a kép méretére vonatkozó számok mások"""
import inspect
import re
import textwrap

import numpy as np
import scipy.ndimage as nd

import domborzat

W, H = 384, 240


def csere(s, *parok):
    for a, b in parok:
        assert a in s, a
        s = s.replace(a, b)
    return s


def _kep():
    s = csere(textwrap.dedent(inspect.getsource(domborzat.Vaszon.kep)),
              ("self.w // szeles, SS * szeles", "int(self.w / szeles), int(SS * szeles)"),
              ("nd.gaussian_filter(v, 1)", "nd.gaussian_filter(v, (1, 2))"),
              ("np.where(self.e[:, ::szeles] != 255, self.e[:, ::szeles], ki)", "ki"))
    g = dict(vars(domborzat))
    exec(s, g)
    return g["kep"]


domborzat.Vaszon.kep_finom = _kep()


def zaj(r, h, sz):
    """a 96 széles zaj nyújtva: ugyanazok a foltok, sima széllel"""
    return nd.zoom(nd.gaussian_filter(r.uniform(-1, 1, (h, 96)), sz), (1, 4), order=1)


def hatter(v, i):
    """v: a pálya világa, i: hányadik háttér -> 240 x 384 színkód (IRGB)"""
    s = inspect.getsource(v.hatter)
    mag = "v.kep(" not in s                     # az 5. pálya: domborzat nélkül, képletekből
    for a, b in (("v.kep(", "v.kep_finom("), ("szeles=2", "szeles=.5"), ("np.arange(0, 192, 2)", "np.arange(0, 192, .5)"),
                 ("X // 2 % 4", "(X * 2).astype(int) % 4"), ("np.mgrid[:304, :96]", "np.mgrid[:304, :384]"),
                 ("np.mgrid[:240, :96]", "np.mgrid[:240, :384]"), ("reshape(304, 4, 96, 8)", "reshape(304, 4, 384, 2)"),
                 ("np.zeros((240, 96)", "np.zeros((240, 384)"), ("k[y, x] =", "k[y, x * 4:x * 4 + 2] ="),
                 ("k[y:y + 2, x] =", "k[y:y + 2, x * 4:x * 4 + 3] ="), ("k[60:63, x - 1:x + 1]", "k[60:63, x * 4 - 4:x * 4 + 4]")):
        s = s.replace(a, b)
    s = re.sub(r"nd\.gaussian_filter\(r\.uniform\(-1, 1, \((\d+), 96\)\), ([^)]*\)|\d+)\)", r"zaj(r, \1, \2)", s)
    if mag:
        s = csere(s, ("    z = zaj", "    X = X / 4\n    z = zaj"), ("k[r.randint(0, 240), r.randint(0, 96)] =", "k[r.randint(0, 240), r.randint(0, 191) * 2:][:2] ="))
    g = dict(vars(v), zaj=zaj)
    exec(s, g)
    k = g["hatter"](i)
    assert k.shape == (H, W), k.shape
    return np.where(k == domborzat.T, 0, k).astype(np.uint8)
