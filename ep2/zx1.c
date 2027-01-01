/* ZX1 tömörítő a 2dfx UNZX1 parancsához, darabokban és több szálon.
   zx1 <be> <ki> <darab>: a kimenetben darabonként 4 bájt hossz, aztán a tömörített adat.
   Az optimális elemzés módszere Einar Saukas nyílt leírása szerint; a távolságok közül csak a táj soraihoz (96 bájt) és 32 bájtos ismétlődéséhez illőket próbálja, hogy gyors maradjon. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#define HOSSZ 2048                              /* egy ismétlés legfeljebb ilyen hosszú */
#define TAV 32000
static int tavok[TAV], tavdb;
typedef struct B { struct B *lanc; int bit, hol, tav, hiv; } B;
typedef struct { const unsigned char *be; int n; unsigned char *ki; int kn; } F;
static int gamma_(int v) { int b = 1; while (v > 1) { b += 2; v >>= 1; } return b; }
typedef struct { B *szabad; } Tar;
static B *uj(Tar *t, int bit, int hol, int tav, B *lanc) {
    B *p = t->szabad;
    if (p) {
        t->szabad = p->lanc;
    } else {
        int i;
        p = malloc(sizeof(B) * 4096);
        for (i = 1; i < 4096; i++) p[i].lanc = i < 4095 ? p + i + 1 : 0;
        t->szabad = p + 1;
    }
    p->bit = bit; p->hol = hol; p->tav = tav; p->lanc = lanc; p->hiv = 0;
    if (lanc) lanc->hiv++;
    return p;
}
static void el(Tar *t, B *p) {
    while (p && --p->hiv == 0) { B *k = p->lanc; p->lanc = t->szabad; t->szabad = p; p = k; }
}
static void tesz(Tar *t, B **h, B *p) { p->hiv++; el(t, *h); *h = p; }
static void *munka(void *q) {
    F *f = q; const unsigned char *d = f->be; int n = f->n, i, o;
    Tar t = {0};
    B **lit = calloc(TAV + 1, sizeof *lit), **egy = calloc(TAV + 1, sizeof *egy), **opt = calloc(n + 1, sizeof *opt);
    int *eh = calloc(TAV + 1, sizeof *eh), *bh = calloc(n + 2, sizeof *bh);
    bh[2] = 2;
    tesz(&t, &egy[1], uj(&t, -1, -1, 1, 0));
    for (i = 0; i < n; i++) {
        int bm = 2, s;
        for (s = 0; s < tavdb; s++) {
            o = tavok[s];
            if (o > i && o > 1) break;
            if (i && i >= o && d[i] == d[i - o]) {
                if (lit[o]) {
                    int h = i - lit[o]->hol, b = lit[o]->bit + 1 + gamma_(h);
                    tesz(&t, &egy[o], uj(&t, b, i, o, lit[o]));
                    if (!opt[i] || opt[i]->bit > b) tesz(&t, &opt[i], egy[o]);
                }
                if (eh[o] < HOSSZ) eh[o]++;
                if (eh[o] > 1) {
                    if (bm < eh[o]) {
                        int b = opt[i - bh[bm]]->bit + gamma_(bh[bm] - 1);
                        do {
                            int b2;
                            bm++;
                            b2 = opt[i - bm]->bit + gamma_(bm - 1);
                            if (b2 <= b) { bh[bm] = bm; b = b2; } else bh[bm] = bh[bm - 1];
                        } while (bm < eh[o]);
                    }
                    {
                        int h = bh[eh[o]], b = opt[i - h]->bit + (o > 128 ? 17 : 9) + gamma_(h - 1);
                        if (!egy[o] || egy[o]->hol != i || egy[o]->bit > b) {
                            tesz(&t, &egy[o], uj(&t, b, i, o, opt[i - h]));
                            if (!opt[i] || opt[i]->bit > b) tesz(&t, &opt[i], egy[o]);
                        }
                    }
                }
            } else {
                eh[o] = 0;
                if (egy[o]) {
                    int h = i - egy[o]->hol, b = egy[o]->bit + 1 + gamma_(h) + h * 8;
                    tesz(&t, &lit[o], uj(&t, b, i, 0, egy[o]));
                    if (!opt[i] || opt[i]->bit > b) tesz(&t, &opt[i], lit[o]);
                }
            }
        }
    }
    {   /* kiírás: a láncot megfordítva */
        B *p = opt[n - 1], *e = 0; int be = 0, bi = -1, m = 128, utolso = 1, elso = 1;
        unsigned char *k = f->ki = calloc(n * 2 + 64, 1); int kn = 0;
#define BIT(v) do { if (m == 128) bi = kn++; if (v) k[bi] |= m; m = m == 1 ? 128 : m >> 1; } while (0)
#define GAMMA(v) do { int g_ = 2, v_ = (v); while (g_ <= v_) g_ <<= 1; g_ >>= 1; while (g_ >>= 1) { BIT(1); BIT(v_ & g_); } BIT(0); } while (0)
        while (p) { B *l = p->lanc; p->lanc = e; e = p; p = l; }
        for (p = e->lanc; p; e = p, p = p->lanc) {
            int h = p->hol - e->hol, j;
            if (!p->tav) {
                if (!elso) BIT(0);
                elso = 0;
                GAMMA(h);
                for (j = 0; j < h; j++) k[kn++] = d[be++];
            } else if (!e->tav && p->tav == utolso) {
                BIT(0); GAMMA(h); be += h;
            } else {
                BIT(1);
                if (p->tav > 128) {
                    int x = 32512 - p->tav;
                    k[kn++] = (x & 254) | 1;
                    k[kn++] = (x >> 8) << 1 | (x & 1);
                } else k[kn++] = 256 - 2 * p->tav;
                GAMMA(h - 1); be += h; utolso = p->tav;
            }
        }
        BIT(1); k[kn++] = 255; k[kn++] = 255;
        f->kn = kn;
        if (be != n) { fprintf(stderr, "zx1: %d != %d\n", be, n); exit(1); }
    }
    return 0;        /* (a tár a program végéig marad) */
}
int main(int c, char **v) {
    FILE *q = fopen(v[1], "rb"); long n; unsigned char *d; int db = atoi(v[3]), m, i, j;
    fseek(q, 0, SEEK_END); n = ftell(q); rewind(q); d = malloc(n); if (fread(d, 1, n, q) != (size_t)n) return 1; fclose(q);
    for (i = 1; i <= TAV; i++) if (i <= 400 || i % 32 == 0) tavok[tavdb++] = i;
    m = (n + db - 1) / db;
    F *f = calloc(m, sizeof *f); pthread_t *t = calloc(m, sizeof *t);
    for (i = 0; i < m; i++) { f[i].be = d + (long)i * db; f[i].n = i == m - 1 ? n - (long)i * db : db; }
    for (i = 0; i < m; i += 4) {
        for (j = i; j < i + 4 && j < m; j++) pthread_create(t + j, 0, munka, f + j);
        for (j = i; j < i + 4 && j < m; j++) pthread_join(t[j], 0);
    }
    q = fopen(v[2], "wb");
    for (i = 0; i < m; i++) { fwrite(&f[i].kn, 4, 1, q); fwrite(f[i].ki, 1, f[i].kn, q); }
    fclose(q);
    return 0;
}
