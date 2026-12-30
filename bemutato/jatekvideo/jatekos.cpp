#include <cstdint>
extern "C" uint8_t *psram_array;
#include <unistd.h>
#include <sys/wait.h>
#include <poll.h>
#include <cmath>
// TVC demó - natív ep128emu tesztmeghajtó (az Ep128web emulátormagjával)
//   harness <rom-csomag> <név> <másodperc>
// Környezet: MACHINE (tvc64-12 | tvc64p-22 | tvc32-12), SHOTS="mp,mp,..."
// (képernyőképek PPM-ben a SHOTDIR könyvtárba, név: shot_<mp>.ppm),
// WAV=fájl (hangfelvétel a betöltéstől), TRACE=1 (PC másodpercenként),
// DUMP=cím,hossz (hex, a végén).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
#include <sys/stat.h>
extern "C" {
void ep_card_mouse(int); void ep_set_mouse(int,int,int,int); void ep_amiga_mouse_enable(int,int); void ep_amiga_mouse(int,int,int);
void ep_write_memory(int,int);
int ep_tvc_card_put_file(const char*,const char*); int ep_tvc_card_usb(int); int ep_usb_put(const char*,const char*); int ep_usb_get(const char*,const char*); void ep_tvc_card_select_drive(int);
const char *ep_last_error();
int ep_init(int);
int ep_set_machine_type(int);
int ep_reset_memory(int);
int ep_load_rom(int, const char *, int);
int ep_reset(int);
void ep_set_tvc_slot(int, int);
int ep_run(int);
int ep_pc();
int ep_read_memory(int);
void ep_set_key(int, int);
int ep_unpack_rom_package(const char *, const char *);
const float *ep_audio_buffer();
int ep_audio_frames();
void ep_audio_clear();
const uint32_t *ep_frame_buffer();
int ep_frame_width();
int ep_frame_height();
}
static std::vector<int16_t> audio;
static bool recording = false;
static void step()
{
  ep_run(20000);
  if (recording) {
    const float *b = ep_audio_buffer();
    int n = ep_audio_frames();
    for (int i = 0; i < n; i++) {
      float v = b[i * 2] * 32767.0f;
      audio.push_back(int16_t(v > 32767 ? 32767 : (v < -32768 ? -32768 : v)));
    }
  }
  ep_audio_clear();
}
static void runMs(int ms) { for (int i = 0; i < ms / 20; i++) step(); }
static void key(int k) { ep_set_key(k, 1); runMs(100); ep_set_key(k, 0); runMs(100); }
static void typeText(const char *t)
{
  static const int lcodes[26] = {0x0E,0x02,0x03,0x0B,0x15,0x0C,0x0A,0x08,0x48,0x30,0x32,0x34,0x40,
                                 0x00,0x4A,0x4C,0x11,0x13,0x0D,0x14,0x10,0x04,0x16,0x05,0x06,0x12};
  static const int digits[10] = {0x4B,0x19,0x1E,0x1D,0x1B,0x1C,0x1A,0x18,0x28,0x2A};
  for (; *t; t++) {
    if (*t == '"') {
      ep_set_key(0x07, 1); runMs(60); ep_set_key(0x1E, 1); runMs(80); ep_set_key(0x1E, 0); runMs(40);
      ep_set_key(0x07, 0); runMs(60);
    } else if (*t >= 'a' && *t <= 'z') key(lcodes[*t - 'a']);
    else if (*t >= '0' && *t <= '9') key(digits[*t - '0']);
    else if (*t == ' ') key(0x46);
    else if (*t == '\n') key(0x3E);
  }
}
static void writeWav(const char *fn, int rate)
{
  FILE *f = std::fopen(fn, "wb");
  if (!f) return;
  uint32_t n = uint32_t(audio.size()) * 2;
  auto u32 = [&](uint32_t v) { std::fwrite(&v, 4, 1, f); };
  auto u16 = [&](uint16_t v) { std::fwrite(&v, 2, 1, f); };
  std::fwrite("RIFF", 1, 4, f); u32(36 + n); std::fwrite("WAVEfmt ", 1, 8, f);
  u32(16); u16(1); u16(1); u32(rate); u32(rate * 2); u16(2); u16(16);
  std::fwrite("data", 1, 4, f); u32(n);
  std::fwrite(audio.data(), 2, audio.size(), f);
  std::fclose(f);
}
static void shot(const std::string &fn)
{
  int w = ep_frame_width(), h = ep_frame_height();
  const uint32_t *fb = ep_frame_buffer();
  if (FILE *f = std::fopen(fn.c_str(), "wb")) {
    std::fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) {
      uint32_t px = fb[i];
      std::fputc(px & 255, f); std::fputc((px >> 8) & 255, f); std::fputc((px >> 16) & 255, f);
    }
    std::fclose(f);
  }
}
// ---- JATEK: előre gondolkodó játékos. A[] = haj_x haj_y allapot fegyver szint hajok vedett targy_f targy_x ell golyo toltes pont
static int M(unsigned a) { return int(ep_read_memory(int(a))) & 255; }
static void irany(int d) { static const int dx[9] = {0,1,-1,0,0,1,-1,1,-1}, dy[9] = {0,0,0,-1,1,-1,-1,1,1};
  ep_set_key(0x70, dx[d] > 0); ep_set_key(0x71, dx[d] < 0); ep_set_key(0x73, dy[d] < 0); ep_set_key(0x72, dy[d] > 0); }
static long pontja(unsigned p) { long v = 0; for (int i = 0; i < 7; i++) v = v * 10 + (M(p + i) - '0'); return v; }
struct Terv { int d, n, d2, n2; };
static float probal(const unsigned *A, Terv t, int elozo, int HOR) {
  static unsigned hp = 0, fe = 0; static int init = 0; if (!init) { init = 1; if (const char *w = std::getenv("FOHP")) std::sscanf(w, "%x", &hp); if (const char *w = std::getenv("FELHO")) std::sscanf(w, "%x", &fe); }
  auto HP = [&] { return hp ? M(hp) + M(hp+1) + M(hp+2) : 0; }; int h0 = HP(), benn = 0;
  long p0 = pontja(A[12]); int f = 0, st = 0; double kozel = 0; int x0 = M(A[0]), y0 = M(A[1]); int tar = M(A[7]) > 0;
  for (; f < HOR; f++) { irany(f < t.n ? t.d : f < t.n + t.n2 ? t.d2 : 0); ep_run(20000); ep_audio_clear(); if (M(A[2])) break;
    int hx = M(A[0]), hy = M(A[1]); if (fe) benn += M(fe) < 15;
    for (int i = 0; i < 6; i++) { unsigned e = A[10] + 9 * i; if (M(e)) { double d = std::hypot(M(e+2) - hx, M(e+4) - hy); if (d < 26) kozel += (26 - d) / 26; } }
    for (int i = 0; i < 6; i++) { unsigned e = A[9] + 16 * i; if (M(e) == 1) { double d = std::hypot(M(e+2) - hx, M(e+3) - hy); if (d < 34) kozel += (34 - d) / 34; } } }
  double s = 0; int x = M(A[0]), y = M(A[1]);
  if (f < HOR) s -= 5000 - f * 40;
  s += std::min(1200L, pontja(A[12]) - p0) * .11; { int d = h0 - HP(); if (d > 0) s += std::min(60, d) * 2.5; } s += benn * 1.6; (void)tar;
  s -= kozel * 2.2; s -= std::abs(x - 96) * .12 + (std::abs(x - 96) > 62 ? (std::abs(x - 96) - 62) * 1.2 : 0);
  s -= y > 178 ? (y - 178) * .5 : y < 158 ? (158 - y) * .6 : 0;
  static const int dx[9] = {0,1,-1,0,0,1,-1,1,-1}, dy[9] = {0,0,0,-1,1,-1,-1,1,1};
  if (t.d) s -= 14; if (dx[t.d] * dx[elozo] < 0 || dy[t.d] * dy[elozo] < 0) s -= 45; if (t.d == elozo && t.d) s += 8; if (t.d > 2) s -= 6;
  { static int fe = std::getenv("FEGY") ? std::atoi(std::getenv("FEGY")) : -1; if (fe >= 0 && M(A[3]) != fe) s -= 900; }
  if (t.d && x == x0 && y == y0) s -= 60; (void)st;
  return float(s); }
static Terv tervez(const unsigned *A, int elozo) {
  static unsigned mag = std::getenv("MAG") ? std::atoi(std::getenv("MAG")) * 7919u + 1 : 1; auto R = [&](int n) { mag = mag * 1103515245u + 12345u; return int((mag >> 16) % n); };
  std::fflush(0); Terv jo{0,14,0,0}; float js = -1e9;
  for (int kor = 0; kor < 3; kor++) {
    std::vector<Terv> l; if (!kor) { l.push_back({0,14,0,0}); for (int d = 1; d < 9; d++) { l.push_back({d,14,0,0}); l.push_back({d,30,0,0}); } l.push_back({1,46,0,0}); l.push_back({2,46,0,0}); }
    else for (int i = 0; i < 28; i++) l.push_back({R(9), 10 + R(3) * 6, R(9), 12 + R(4) * 8});
    int HOR = kor ? 70 : 64; static int par = std::getenv("PAR") ? std::atoi(std::getenv("PAR")) : 2;
    std::vector<int> fd(l.size(), -1); size_t k = 0, kesz = 0; std::vector<float> e(l.size(), -1e9);
    auto indit = [&](size_t i) { int p[2]; if (pipe(p)) return; if (!fork()) { close(p[0]); float v = probal(A, l[i], elozo, HOR); if (write(p[1], &v, 4) != 4) {} _exit(0); } close(p[1]); fd[i] = p[0]; };
    while (kesz < l.size()) { while (k < l.size() && k - kesz < size_t(par)) indit(k++);
      std::vector<pollfd> q; std::vector<size_t> ix; for (size_t i = 0; i < l.size(); i++) if (fd[i] >= 0) { q.push_back({fd[i], POLLIN, 0}); ix.push_back(i); }
      poll(q.data(), q.size(), -1); for (size_t j = 0; j < q.size(); j++) if (q[j].revents) { if (read(fd[ix[j]], &e[ix[j]], 4) != 4) {} close(fd[ix[j]]); fd[ix[j]] = -1; kesz++; waitpid(-1, 0, 0); } }
    for (size_t i = 0; i < l.size(); i++) if (e[i] > js) js = e[i], jo = l[i];
    if (js > -1500) break; }
  if (js < -1500) std::printf("SZOROS %.0f\n", js);
  return jo; }
static std::string konyvtar() { return "/tmp/tvcroms" + std::to_string(getpid()); }
int main(int argc, char **argv)
{
  if (argc < 4) { std::fprintf(stderr, "usage: %s pkg name seconds\n", argv[0]); return 2; }
  mkdir(konyvtar().c_str(), 0755);
  if (ep_init(48000) != 0 || ep_set_machine_type(1) != 0) { std::fprintf(stderr, "init %s\n", ep_last_error()); return 1; }
  if (ep_unpack_rom_package(argv[1], konyvtar().c_str()) < 10) { std::fprintf(stderr, "unpack %s\n", ep_last_error()); return 1; }
  std::string machine = std::getenv("MACHINE") ? std::getenv("MACHINE") : "tvc64-12";
  bool b12 = machine.find("-12") != std::string::npos;
  ep_reset_memory(machine == "tvc32-12" ? 48 : (machine == "tvc64-12" ? 80 : 128));
  const struct { int seg; const char *f; } roms[] = {{0, b12 ? "tvc12_sys.rom" : "tvc22_sys.rom"},
                                                     {2, b12 ? "tvc12_ext.rom" : "tvc22_ext.rom"},
                                                     {4, "tvcfileio.rom"}};
  for (auto &r : roms) {
    std::string p = std::string(konyvtar() + "/") + r.f;
    if (ep_load_rom(r.seg, p.c_str(), 0) != 0) { std::fprintf(stderr, "rom %s: %s\n", r.f, ep_last_error()); return 1; }
  }
  ep_set_tvc_slot(2, 5);
  if (std::getenv("AMIGA")) { ep_set_tvc_slot(1, 3); ep_amiga_mouse_enable(1, 0); }
  if (std::getenv("PENDRIVE")) {
    if (ep_tvc_card_usb(16)) std::printf("usb %s\n", ep_last_error());
    std::string l(std::getenv("PENDRIVE")); size_t p = 0;
    while (p < l.size()) { size_t q = l.find(',', p); if (q == std::string::npos) q = l.size(); std::string e = l.substr(p, q - p); size_t k = e.find('='); if (ep_usb_put(e.substr(0,k).c_str(), e.substr(k+1).c_str())) std::printf("put %s\n", ep_last_error()); p = q + 1; }
  }
  ep_reset(1);
  runMs(4000);
  key(0x3E); runMs(3000); { int v = std::getenv("PENDRIVE") ? 0x82 : 0x81; ep_write_memory(0x0B05,v); ep_write_memory(0x0B0D,v); }
  std::string cmd = std::string(" load \"") + argv[2] + "\"\n";
  recording = true;
  typeText(cmd.c_str());
  double secs = std::atof(argv[3]);
  std::vector<double> shots;
  if (const char *s = std::getenv("SHOTS")) {
    std::string all(s);
    size_t p = 0;
    while (p < all.size()) {
      shots.push_back(std::atof(all.c_str() + p));
      size_t q = all.find(',', p);
      if (q == std::string::npos) break;
      p = q + 1;
    }
  }
  std::string dir = std::getenv("SHOTDIR") ? std::getenv("SHOTDIR") : ".";
  bool trace = std::getenv("TRACE") != 0;
  // VIDEO=fájl.mp4: minden második képkocka (25 fps) az ffmpeg-nek, a demó
  // indulásától; a hangot a WAV-ból utólag keverjük hozzá
  FILE *vid = 0;
  long vframes = 0;
  long fr = 0, total = long(secs * 50);
  size_t si = 0;
  for (; fr < total; fr++) {
    if (const char *g = std::getenv("GEP")) if (const char *jt = std::getenv("JATEK")) {
      static unsigned A[13]; static int hat = 0, d = 0, d2 = 0, n2 = 0, n = 0; static double ta = std::atof(jt);
      if (!A[0]) std::sscanf(g, "%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x", A,A+1,A+2,A+3,A+4,A+5,A+6,A+7,A+8,A+9,A+10,A+11,A+12);
      if (fr / 50.0 >= ta && M(0x38) == 0xC3) {
        ep_set_key(0x74, 1);
        if (M(A[2])) { irany(0); hat = 0; d = 0; n2 = 0; }
        else if (hat <= 0) { if (n2) { d = d2; hat = n2; n2 = 0; } else { Terv t = tervez(A, d); d = t.d; n = t.n; d2 = t.d2; n2 = t.n2; hat = n; }
          { static int arc = std::getenv("ARC") ? std::atoi(std::getenv("ARC")) : 0; int db = 0; for (int i = 0; i < 6; i++) db += M(A[9] + 16 * i) == 1 && M(A[9] + 16 * i + 3) > 30; for (int i = 0; i < 6; i++) db += M(A[10] + 9 * i) == 1; static int le = 0; if (le) { ep_set_key(0x0F, 0); le = 0; } else if (arc && M(A[11]) >= arc && db >= 4) { ep_set_key(0x0F, 1); le = 1; std::printf("ARC %.2f\n", fr / 50.0); } }
          irany(d); if (std::getenv("NAPLO")) std::printf("J %.2f %d x=%d y=%d irany=%d hossz=%d\n", fr / 50.0, M(A[2]), M(A[0]), M(A[1]), d, hat); }
        hat--; } }
    step();
    double now = fr / 50.0;
    if (const char *kk = std::getenv("EG")) { static int dx, dy, gb, be; std::string q(kk); size_t p = 0;
      while (p < q.size()) { double t; char w[40]; int a, b, c; if (std::sscanf(q.c_str()+p, "%lf:%39[^,]", &t, w) == 2 && fr == long(t*50)) {
        if (w[0] == 'm') be = 1, ep_card_mouse(1); else if (w[0] == 'p') be = 0, ep_card_mouse(0); else if (std::sscanf(w, "%d/%d/%d", &a, &b, &c) == 3) dx = a, dy = b, gb = c; }
        p = q.find(',', p); if (p == std::string::npos) break; p++; }
      if (be) ep_set_mouse(dx, dy, gb, 0); }
    if (std::getenv("AMIGA") && fr >= 450 && fr < 500) ep_amiga_mouse(6, -4, fr > 475);
    if (const char *kk = std::getenv("KEYS")) {
      std::string q(kk); size_t p = 0;
      while (p < q.size()) { double t; int c, on; if (std::sscanf(q.c_str()+p, "%lf:%x:%d", &t, &c, &on) == 3 && fr == long(t*50)) ep_set_key(c, on);
        p = q.find(',', p); if (p == std::string::npos) break; p++; } }
    if (const char *w = std::getenv("SZABAD")) {        // szabad, toltes, sor, feny, villam_t, lov
      unsigned q[6]; std::sscanf(w, "%x,%x,%x,%x,%x,%x", q, q+1, q+2, q+3, q+4, q+5); auto m = [&](unsigned a) { return int(ep_read_memory(int(a))) & 255; };
      int v = m(q[0]) | m(q[0]+1) << 8; static int elo = -1;
      if (fr > 200 && v < 700 && v != elo) std::printf("szabad %.2f %d sor=%d toltes=%d feny=%d villam=%d lov=%d,%d,%d,%d,%d\n", now, v, m(q[2]), m(q[1]), m(q[3]), m(q[4]), m(q[5]), m(q[5]+6), m(q[5]+12), m(q[5]+18), m(q[5]+24));
      elo = v; }
    if (const char *w = std::getenv("DUMP")) { unsigned d; std::sscanf(w, "%x", &d); static int e1 = -1, e2 = -1; auto m = [&](unsigned a) { return int(ep_read_memory(int(a))) & 255; };
      int a1 = m(d) | m(d+1) << 8, a2 = m(d+8);
      if (now > 1 && (a1 != e1 || a2 != e2)) std::printf("MIN %.2f min=%d kihagyott=%d\n", now, a1, a2); e1 = a1; e2 = a2; }
    if (const char *w = std::getenv("NEZ")) {           // címek figyelése: minden változás
      static std::string e; std::string s(w), k; size_t p = 0; char b[32];
      while (p < s.size()) { unsigned ad; if (std::sscanf(s.c_str()+p, "%x", &ad) == 1) { std::snprintf(b, sizeof b, " %02x", int(ep_read_memory(int(ad))) & 255); k += b; } p = s.find(',', p); if (p == std::string::npos) break; p++; }
      if (k != e) std::printf("NEZ %.2f%s\n", now, k.c_str()); e = k; }
    if (const char *pk = std::getenv("POKE")) {
      std::string q(pk); size_t p = 0;
      while (p < q.size()) { double t; unsigned ad, v; if (std::sscanf(q.c_str()+p, "%lf:%x:%x", &t, &ad, &v) == 3 && fr == long(t*50)) ep_write_memory(ad, v);
        p = q.find(',', p); if (p == std::string::npos) break; p++; } }
    if (const char *g = std::getenv("GEP")) {           // haj_x haj_y allapot fegyver szint hajok vedett targy_f targy_x ell golyo toltes pont
      static unsigned A[13]; static bool ok = false; static int L[8]; static int le = -1; static bool tuz = false;
      if (!ok) { std::sscanf(g, "%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x,%x", A,A+1,A+2,A+3,A+4,A+5,A+6,A+7,A+8,A+9,A+10,A+11,A+12); ok = true; }
      auto m = [&](unsigned a) { return int(ep_read_memory(int(a))) & 255; };
      if (m(0x38) == 0xC3 && fr > 60) {
        int u[8] = {m(A[2]), m(A[3]), m(A[4]), m(A[5]), m(A[7]), m(A[6]) > 0, m(A[11]) / 32, 0};
        if (std::memcmp(u, L, sizeof u)) { std::memcpy(L, u, sizeof u);
          std::printf("%.2f allapot=%d fegyver=%d szint=%d hajok=%d targy=%d vedett=%d toltes=%d pont=", now, u[0],u[1],u[2],u[3],u[4],u[5],m(A[11]));
          for (int i = 0; i < 6; i++) std::putchar(m(A[12] + i)); std::putchar('\n'); }
        if (const char *w = std::getenv("ORZO")) { unsigned p, h; std::sscanf(w, "%x,%x", &p, &h); static std::vector<int> e; if (e.empty()) for (unsigned i = 0; i < h; i++) e.push_back(m(p + i)); for (unsigned i = 0; i < h; i++) if (m(p + i) != e[i]) { std::printf("ORZO %.2f %x: %d -> %d\n", now, p + i, e[i], m(p + i)); e[i] = m(p + i); } }
        if (std::getenv("UTAK")) { std::printf("U %ld %d", fr, m(A[2])); for (int i = 0; i < 6; i++) { unsigned e = A[9] + 16 * i; std::printf(" %d:%d:%d:%d", m(e), m(e+8), m(e+2), m(e+3)); } std::printf("\n"); }
        if (const char *w = std::getenv("FO")) { unsigned f[6]; std::sscanf(w, "%x,%x,%x,%x,%x,%x", f, f+1, f+2, f+3, f+4, f+5); if (std::getenv("HELY")) std::printf("H %ld %d %d %d\n", vframes, m(f[0]), m(f[1]), m(f[2])); static int e = -1; int v = m(f[0]) * 65536 + (m(f[3]) / 10) * 1024 + (m(f[3]+1) / 10) * 64 + m(f[3]+2) / 10; if (v != e) std::printf("FO %.2f allapot=%d x=%d y=%d hp=%d,%d,%d st=%d\n", now, m(f[0]), m(f[1]), m(f[2]) - 96, m(f[3]), m(f[3]+1), m(f[3]+2), m(f[4])); e = v; }
        if (std::getenv("ELET") && m(A[5]) < 3) ep_write_memory(A[5], 3);
        if (std::getenv("BOT") && now >= std::atof(std::getenv("BOT"))) {
          int hx = m(A[0]), hy = m(A[1]), cel = 108, jo = 999;
          for (int i = 0; i < 6; i++) { unsigned e = A[9] + 16 * i; if (m(e) == 1 && m(e+3) < hy - 30) { int d = std::abs(m(e+2) - hx) + (hy - m(e+3)) / 3; if (d < jo) jo = d, cel = m(e+2); } }
          if (m(A[7])) cel = m(A[8]);
          if (const char *w = std::getenv("RON")) { unsigned p; std::sscanf(w, "%x", &p); static int e = 0; int v = (m(p) > 0) + (m(p + 9) > 0); if (v != e) std::printf("RON %.2f %d db, szint=%d ido=%d,%d\n", now, v, m(A[4]), m(p), m(p+9)); e = v; for (int i = 0; i < 2; i++) if (m(p + 9 * i)) cel = m(p + 9 * i + 2); }
          int ker = 0;                                    // kitérés
          for (int i = 0; i < 3; i++) { unsigned e = A[10] + 9 * i; if (m(e) == 1 && m(e+4) > hy - 60 && m(e+4) < hy + 10 && std::abs(m(e+2) - hx) < 20) ker = m(e+2) >= hx ? -1 : 1; }
          for (int i = 0; i < 6; i++) { unsigned e = A[9] + 16 * i; if (m(e) == 1 && m(e+3) > hy - 45 && m(e+3) < hy + 25 && std::abs(m(e+2) - hx) < 24) ker = m(e+2) >= hx ? -1 : 1; }
          int ir = ker ? ker : cel > hx + 3 ? 1 : cel < hx - 3 ? -1 : 0;
          if (std::getenv("VAK")) ir = 0;
          if (const char *w = std::getenv("CELOZ")) { unsigned f[2]; std::sscanf(w, "%x,%x", f, f+1); if (m(f[0]) >= 3) { int cx = m(f[1]) + 76, x = m(A[0]); ir = std::abs(cx - x) < 4 ? 0 : cx > x ? 1 : -1; } }
          if (ir != le) { ep_set_key(0x70, ir > 0); ep_set_key(0x71, ir < 0); le = ir; }
          bool t = (m(A[2]) == 0 && fr > 400) || fr % 100 < 50; if (t != tuz) { ep_set_key(0x74, t); tuz = t; }
          ep_set_key(0x0F, m(A[11]) > 60 && fr % 400 < 4);
        }
      }
    }
    // a demó saját ideje: a mag fut (0038h: JP), a V_FRAME (0F00h) számlál
    static bool seen = false;
    if (std::getenv("DEMOTIME")) {
      if (ep_read_memory(0x38) == 0xC3) seen = true;
      else if (seen && std::getenv("CRASHDUMP")) {
        std::printf("CRASH pc=%04x\n", ep_pc());
        for (int a = 0; a < 0x100; a++) std::printf("%02x%s", ep_read_memory(a), (a & 31) == 31 ? "\n" : " ");
        return 3;
      }
      if (ep_read_memory(0x38) != 0xC3) now = -1;
      else now = (ep_read_memory(0x0F00) | (ep_read_memory(0x0F01) << 8)) / 50.0;
    }
    if (trace && (fr % 50 == 0 || (std::getenv("TRACEFROM") && now >= std::atof(std::getenv("TRACEFROM")) - 0.0)))
      std::printf("t=%.2f pc=%04x m38=%02x sp?\n", now, ep_pc(), ep_read_memory(0x38));
    if (std::getenv("VIDEO") && now >= 0) {
      int w = ep_frame_width(), h = ep_frame_height();
      if (!vid) {
        char cmd[512];
        std::snprintf(cmd, sizeof cmd, "ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s %dx%d -r 50 -i - "
                      "-vf scale=%d:%d:flags=neighbor -c:v libx264rgb -preset ultrafast -crf 0 '%s'",
                      w, h, w, h * 2, std::getenv("VIDEO"));
        vid = popen(cmd, "w");
        std::printf("video_start_sample=%zu\n", audio.size());
      }
      const uint32_t *fb = ep_frame_buffer();
      std::vector<uint8_t> row(size_t(w) * 3);
      for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) {
          uint32_t px = fb[y * w + x];
          row[x * 3] = px & 255; row[x * 3 + 1] = (px >> 8) & 255; row[x * 3 + 2] = (px >> 16) & 255;
        }
        std::fwrite(row.data(), 1, row.size(), vid);
      }
      vframes++;
    }
    while (si < shots.size() && now >= shots[si] && now >= 0) {
      char b[64]; std::snprintf(b, sizeof b, "/shot_%06.2f.ppm", shots[si]);
      shot(dir + b);
      si++;
    }
  }
  if (vid) pclose(vid);
  if (const char *w = std::getenv("WAV")) writeWav(w, 48000);
  if (const char *d = std::getenv("DUMP")) {
    unsigned a = 0, n = 0;
    std::sscanf(d, "%x,%x", &a, &n);
    std::printf("dump %04x:", a);
    for (unsigned i = 0; i < n; i++) std::printf(" %02x", ep_read_memory(int(a + i)));
    std::printf("\n");
  }
  if (const char *w = std::getenv("PSR")) { FILE *q = std::fopen(w, "wb"); std::fwrite(psram_array, 1, 8 << 20, q); std::fclose(q); }
  if (const char *w = std::getenv("MENT")) std::printf("ment %d\n", ep_usb_get("/NLSCORES.DAT", w));
  std::printf("pc=%04x\n", ep_pc());
  return 0;
}
