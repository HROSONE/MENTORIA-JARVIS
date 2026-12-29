// LIMPA: a mesma rede de limpeza do OIDN 2.3 (pesos rt_hdr_alb_nrm, Apache 2.0) calculada com as instruções AMX (bf16) do processador, em UM núcleo e linha por linha.
// Sem AMX, a mesma conta sai em inteiros de 16 bits (VNNI): 13 bits por valor, 4 vezes de folga antes de estourar; a imagem é a mesma (ver README).
// Cada camada guarda só as últimas linhas (ficam no cache do núcleo); `linha(y)` calcula o que faltar. Entrada dividida em parte grossa + resto (bf16 tem só 8 bits).
#pragma once
#include <immintrin.h>
#include <sys/syscall.h>
#include <unistd.h>
#include <cpuid.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
extern "C" { __m512 _ZGVeN16v_logf(__m512); __m512 _ZGVeN16v_expf(__m512); }
namespace limpa {
typedef uint16_t B16; static inline void *novo(size_t n) { n = (n + 4095) / 4096 * 4096; void *p = aligned_alloc(4096, n); memset(p, 0, n); return p; }
struct Peso { std::vector<float> w, b; int o, i; };
static std::map<std::string, Peso> lePesos(const char *f) {
  std::map<std::string, Peso> R; FILE *a = fopen(f, "rb"); if (!a) return R; fseek(a, 0, 2); long n = ftell(a); rewind(a); std::vector<char> D(n); if (fread(D.data(), 1, n, a) != (size_t)n) { fclose(a); return R; } fclose(a);
  uint64_t t; memcpy(&t, &D[4], 8); const char *p = &D[t]; uint32_t k; memcpy(&k, p, 4); p += 4; for (uint32_t q = 0; q < k; q++) { uint16_t l; memcpy(&l, p, 2); std::string nm(p + 2, l); p += 2 + l; int nd = *p++; uint32_t s[4] = {1, 1, 1, 1}; memcpy(s, p, 4 * nd); p += 5 * nd + 1; uint64_t o; memcpy(&o, p, 8); p += 8;
    size_t m = size_t(s[0]) * s[1] * s[2] * s[3]; std::vector<float> v(m); const uint16_t *h = (const uint16_t *)&D[o]; for (size_t i = 0; i < m; i++) v[i] = _cvtsh_ss(h[i]); Peso &P = R[nm.substr(0, nm.rfind('.'))]; if (nd == 4) { P.w = v; P.o = s[0]; P.i = s[1]; } else P.b = v; }
  return R; }
// curva de cor do OIDN (PU)
static const float YM = 65504.f; static inline float puf(float y) { return y <= 1.57945760e-06f ? 1.41283765e+03f * y : y <= 3.22087631e-02f ? 1.64593172e+00f * powf(y, 4.31384981e-01f) - 2.94139609e-03f : 1.92653254e-01f * logf(y + 6.26026094e-03f) + 9.98620152e-01f; }
static inline __m512 S(float x) { return _mm512_set1_ps(x); }
static inline __m512 pu(__m512 y) { __m512 a = _mm512_mul_ps(y, S(1.41283765e+03f)), b = _mm512_fmadd_ps(_ZGVeN16v_expf(_mm512_mul_ps(S(4.31384981e-01f), _ZGVeN16v_logf(_mm512_max_ps(y, S(1e-12f))))), S(1.64593172e+00f), S(-2.94139609e-03f)), c = _mm512_fmadd_ps(_ZGVeN16v_logf(_mm512_add_ps(y, S(6.26026094e-03f))), S(1.92653254e-01f), S(9.98620152e-01f)); __mmask16 m0 = _mm512_cmp_ps_mask(y, S(1.57945760e-06f), _CMP_LE_OQ), m1 = _mm512_cmp_ps_mask(y, S(3.22087631e-02f), _CMP_LE_OQ); return _mm512_mask_mov_ps(_mm512_mask_mov_ps(c, m1, b), m0, a); }
static inline __m512 upu(__m512 x) { __m512 a = _mm512_mul_ps(x, S(1 / 1.41283765e+03f)), b = _ZGVeN16v_expf(_mm512_mul_ps(S(1 / 4.31384981e-01f), _ZGVeN16v_logf(_mm512_max_ps(S(1e-12f), _mm512_mul_ps(_mm512_add_ps(x, S(2.94139609e-03f)), S(1 / 1.64593172e+00f)))))), c = _mm512_sub_ps(_ZGVeN16v_expf(_mm512_mul_ps(_mm512_sub_ps(x, S(9.98620152e-01f)), S(1 / 1.92653254e-01f))), S(6.26026094e-03f)); __mmask16 m0 = _mm512_cmp_ps_mask(x, S(2.23151711e-03f), _CMP_LE_OQ), m1 = _mm512_cmp_ps_mask(x, S(3.70974749e-01f), _CMP_LE_OQ); return _mm512_mask_mov_ps(_mm512_mask_mov_ps(c, m1, b), m0, a); }
struct Rede;
#ifdef CRONO
static double TP[20], TI0; static int TQ[20], TT = 0; static inline double seg() { return __rdtsc() * (1 / 2.1e9); } struct Cr { int a; Cr(int n) { double t = seg(); a = TT; TP[a] += t - TI0; TI0 = t; TT = n; } ~Cr() { double t = seg(); TP[TT] += t - TI0; TI0 = t; TT = a; } };
#define CRO(n) Cr cro_(n)
#else
#define CRO(n)
#endif
enum { NADA, METADE, DOBRO, FIM };                                                         // o que a camada faz com o resultado: guarda, reduz à metade (máximo de 2x2), dobra a largura (a altura dobra na leitura) ou entrega em float
struct No { Rede *R = 0; int h = 0, w = 0, c = 0, wg = 0, K = 0, feito = 0, pos = 0; bool dob = false; size_t st = 0; B16 *d = 0; No *a = 0, *b = 0; float *W = 0; B16 *P = 0; float *bias = 0, *fat = 0, *bq = 0, s = 0; int pa = 0, pb = 0; std::vector<int16_t> Q; int nb = 0, or_ = 0, id = 0; const B16 *linha(int y); void calc(int y); void faz(const B16 *const r[3][2], B16 *o, float *of); template <int NP, int NB> void nucleo(const B16 *const r[3][2], int x, int oc, B16 *o, float *of); void fazI(const B16 *const r[3][2], B16 *o, float *of); };
struct Rede {
  int W = 0, H = 0, h = 0, LW = 0; /* LW: largura da imagem; W: a mesma, completada até múltiplo de 16 (Short de 1080) */ No e, c0, c1, c2, c3, c4, a5, b5, a4, b4, a3, b3, a2, b2, a1, b1, d0; B16 *zero = 0, *tmp = 0; float *saida = 0, *planos = 0; const float *C = 0, *A = 0, *N = 0; float esc = 1, nrm = 1; bool ok = false, vn = false;
  void camada(No &n, const std::map<std::string, Peso> &m, const char *nome, No *a, No *b, int pos, int K) {
    const Peso &p = m.at(nome); n.R = this; n.a = a; n.b = b; n.pos = pos; int hh = a->h * (a->dob ? 2 : 1), ww = a->wg; n.h = pos == METADE ? hh / 2 : hh; n.w = pos == METADE ? ww / 2 : ww; n.wg = pos == DOBRO ? n.w * 2 : n.w; n.dob = pos == DOBRO; int oc = (p.o + 31) / 32 * 32; n.nb = p.o <= 16 ? 1 : oc / 16; n.c = oc; n.K = K ? K : n.h; n.st = size_t(n.wg + 2) * oc; if (pos != FIM) n.d = (B16 *)novo(n.K * n.st * 2);
    int ia = a->c, ib = b ? b->c : 0, nt = (ia + ib) / 32; n.P = (B16 *)novo(size_t(n.nb) * 9 * nt * 1024); n.bias = (float *)novo(oc * 4); for (int o = 0; o < p.o; o++) n.bias[o] = p.b[o];
    std::vector<float> f(size_t(n.nb) * 9 * nt * 512, 0.f); int lb = b ? b->or_ : 0, la = p.i - lb;
    auto poe = [&](int o, int i, int k, float v) { f[((size_t(o / 16) * 9 + k) * nt + i / 32) * 512 + (i % 32 / 2) * 32 + o % 16 * 2 + i % 2] = v; };
    for (int o = 0; o < p.o; o++) for (int i = 0; i < la + lb; i++) for (int k = 0; k < 9; k++) { float v = p.w[(size_t(o) * p.i + i) * 9 + k]; int s = i < la ? i : ia + i - la; poe(o, s, k, v); if (!vn) if ((a == &e && i < la) || (b == &e && i >= la)) poe(o, s + 9, k, v); }
    n.or_ = p.o; n.id = &n - &e; if (vn) { // inteiros: cada filtro usa a maior escala em que a soma de tudo no máximo ainda cabe em 32 bits
      n.pa = a == &e ? 5 : na_(a->c); n.pb = b ? (b == &e ? 5 : na_(b->c)) : 0; n.fat = (float *)novo(oc * 4); n.bq = (float *)novo(oc * 4); n.s = pos == FIM ? 1 : esca(n.id); const int np = n.pa + n.pb; n.Q.assign(size_t(n.nb) * 9 * np * 32, 0);
      for (int o = 0; o < p.o; o++) { auto val = [&](int i, int k) { int s = i < la ? i : ia + i - la; return f[((size_t(o / 16) * 9 + k) * nt + s / 32) * 512 + (s % 32 / 2) * 32 + o % 16 * 2 + s % 2]; }; double l1 = 0, mx = 1e-20; for (int i = 0; i < p.i; i++) for (int k = 0; k < 9; k++) { double v = fabs(val(i, k)) / (i < la ? a->s : b->s); l1 += v; mx = std::max(mx, v); } double So = std::min(32767 / mx, 262143 / l1); n.fat[o] = float(n.s / So); n.bq[o] = n.bias[o] * n.s;
        for (int i = 0; i < p.i; i++) { double sc = So / (i < la ? a->s : b->s), er = 0; for (int k = 0; k < 9; k++) { double v = val(i, k) * sc + er, r = std::max(-32767., std::min(32767., nearbyint(v))); er = v - r; int par = i < la ? i / 2 : n.pa + (i - la) / 2, im = (i < la ? i : i - la) % 2; n.Q[((size_t(o / 16) * 9 + k) * np + par) * 32 + o % 16 * 2 + im] = int16_t(r); } } }
      return; }
    // arredonda os pesos para bf16 sem mudar a soma de cada filtro 3x3 (o erro de um peso passa para o próximo menor): sem isso a cor inteira anda um pouco
    for (int o = 0; o < n.nb * 16; o++) for (int i = 0; i < nt * 32; i++) { float *q[9], er = 0; for (int k = 0; k < 9; k++) q[k] = &f[((size_t(o / 16) * 9 + k) * nt + i / 32) * 512 + (i % 32 / 2) * 32 + o % 16 * 2 + i % 2]; std::sort(q, q + 9, [](float *a, float *b) { return fabsf(*a) > fabsf(*b); }); for (int k = 0; k < 9; k++) { float v = *q[k] + er; uint32_t u; memcpy(&u, &v, 4); u = (u + 0x7fff + (u >> 16 & 1)) & 0xffff0000u; float r; memcpy(&r, &u, 4); er = v - r; *q[k] = r; } }
    for (size_t i = 0; i < f.size(); i += 32) _mm512_store_si512(n.P + i, (__m512i)_mm512_cvtne2ps_pbh(_mm512_loadu_ps(&f[i + 16]), _mm512_loadu_ps(&f[i]))); n.or_ = p.o; n.id = &n - &e; }
  static int na_(int c) { return c / 2; }
  float esca(int i) const { static const float M[17] = {1, 2, 2, 2, 1.6f, 1.4f, .8f, .5f, 1.4f, 1.4f, 2.6f, 2.8f, 3.2f, 2.6f, 3.6f, 1.6f, 1}; return i ? 8191 / M[i] : 16383; }   // maior valor visto em cada camada
  bool abre(int w_, int h_, const char *arq) {
    vn = syscall(SYS_arch_prctl, 0x1023, 18) != 0; if (vn) { unsigned a = 7, b, c, d; __cpuid_count(7, 0, a, b, c, d); if (!(b >> 16 & 1) || !(c >> 11 & 1)) return false; } auto m = lePesos(arq); if (m.size() != 16 || w_ < 512) return false; LW = w_; W = (w_ + 15) / 16 * 16; H = h_; h = (H + 15) / 16 * 16;
    zero = (B16 *)novo(size_t(W + 2) * 256 * 2); tmp = (B16 *)novo(size_t(W + 2) * 256 * 2 * 2); saida = (float *)novo(size_t(W) * 16 * 4); planos = (float *)novo(size_t(W + 16) * 4 * 9);
    e.R = this; e.h = h; e.w = e.wg = W; e.c = 32; e.or_ = 9; e.st = size_t(W + 2) * 32; e.K = 128; e.s = esca(0); e.d = (B16 *)novo(e.K * e.st * 2);
    camada(c0, m, "enc_conv0", &e, 0, NADA, 4); camada(c1, m, "enc_conv1", &c0, 0, METADE, 0); camada(c2, m, "enc_conv2", &c1, 0, METADE, 0); camada(c3, m, "enc_conv3", &c2, 0, METADE, 0); camada(c4, m, "enc_conv4", &c3, 0, METADE, 4);
    camada(a5, m, "enc_conv5a", &c4, 0, NADA, 4); camada(b5, m, "enc_conv5b", &a5, 0, DOBRO, 4); camada(a4, m, "dec_conv4a", &b5, &c3, NADA, 4); camada(b4, m, "dec_conv4b", &a4, 0, DOBRO, 4); camada(a3, m, "dec_conv3a", &b4, &c2, NADA, 4); camada(b3, m, "dec_conv3b", &a3, 0, DOBRO, 4);
    camada(a2, m, "dec_conv2a", &b3, &c1, NADA, 4); camada(b2, m, "dec_conv2b", &a2, 0, DOBRO, 4); camada(a1, m, "dec_conv1a", &b2, &e, NADA, 4); camada(b1, m, "dec_conv1b", &a1, 0, NADA, 4); camada(d0, m, "dec_conv0", &b1, 0, FIM, 1); nrm = 1 / puf(YM); return ok = true; }
  void entrada(int y) { CRO(17); // cor na curva PU, albedo e relevo; cada canal em bf16 mais o resto (canais 9 a 17 usam os mesmos pesos)
    B16 *o = e.d + (y % e.K) * e.st + 32; if (y >= H) { memset(o, 0, W * 64); return; } const float *s[3] = {C + size_t(y) * LW * 3, A + size_t(y) * LW * 3, N + size_t(y) * LW * 3}; float *p = planos; const int L = W + 16; for (int k = 0; k < 3; k++) for (int x = 0; x < LW; x++) for (int j = 0; j < 3; j++) p[(k * 3 + j) * L + x] = s[k][x * 3 + j];
    for (int x = 0; x < W; x += 16) { __m512 v[16]; for (int k = 0; k < 3; k++) v[k] = _mm512_mul_ps(pu(_mm512_min_ps(S(YM), _mm512_max_ps(S(0), _mm512_mul_ps(_mm512_loadu_ps(p + k * L + x), S(esc))))), S(nrm)); for (int k = 3; k < 6; k++) v[k] = _mm512_min_ps(S(1), _mm512_max_ps(S(0), _mm512_loadu_ps(p + k * L + x))); for (int k = 6; k < 9; k++) v[k] = _mm512_fmadd_ps(_mm512_min_ps(S(1), _mm512_max_ps(S(-1), _mm512_loadu_ps(p + k * L + x))), S(.5f), S(.5f));
      if (vn) { alignas(64) int16_t q[10][16]; _mm256_store_si256((__m256i *)q[9], _mm256_setzero_si256()); for (int k = 0; k < 9; k++) _mm256_store_si256((__m256i *)q[k], _mm512_cvtsepi32_epi16(_mm512_cvtps_epi32(_mm512_mul_ps(v[k], S(e.s))))); for (int i = 0; i < 16; i++) for (int k = 0; k < 10; k++) o[(x + i) * 32 + k] = B16(q[k][i]); continue; }
      alignas(64) B16 q[32][16]; memset(q, 0, sizeof q); for (int k = 0; k < 9; k++) { __m256i g = (__m256i)_mm512_cvtneps_pbh(v[k]); __m512 r = _mm512_sub_ps(v[k], _mm512_castsi512_ps(_mm512_slli_epi32(_mm512_cvtepu16_epi32(g), 16))); _mm256_store_si256((__m256i *)q[k], g); _mm256_store_si256((__m256i *)q[k + 9], (__m256i)_mm512_cvtneps_pbh(r)); } for (int i = 0; i < 16; i++) for (int k = 0; k < 18; k++) o[(x + i) * 32 + k] = q[k][i]; } if (LW < W) memset(o + LW * 32, 0, size_t(W - LW) * 64); }
  float exposicao() { int nh = (H + 15) / 16, nw = (LW + 15) / 16; double s = 0; int n = 0; for (int i = 0; i < nh; i++) for (int j = 0; j < nw; j++) { int y0 = (long)i * H / nh, y1 = (long)(i + 1) * H / nh, x0 = (long)j * LW / nw, x1 = (long)(j + 1) * LW / nw; float l = 0; for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) { const float *c = C + (size_t(y) * LW + x) * 3; l += .212671f * std::max(0.f, c[0]) + .715160f * std::max(0.f, c[1]) + .072169f * std::max(0.f, c[2]); } l /= (y1 - y0) * (x1 - x0); if (l > 1e-8f) { s += log2f(l); n++; } } return n ? .18f / exp2f(s / n) : 1.f; }
  void roda(const float *c, const float *a, const float *n, float *X) {
    struct alignas(64) { uint8_t pal = 1, ini = 0, r[14] = {0}; uint16_t cb[16] = {0}; uint8_t li[16] = {0}; } cfg; for (int i = 0; i < 8; i++) cfg.cb[i] = 64, cfg.li[i] = 16; if (!vn) _tile_loadconfig(&cfg);
    C = c; A = a; N = n; esc = exposicao(); for (No *q : {&e, &c0, &c1, &c2, &c3, &c4, &a5, &b5, &a4, &b4, &a3, &b3, &a2, &b2, &a1, &b1, &d0}) q->feito = 0;
    float ie = 1 / esc, in = 1 / nrm; alignas(64) float t[3][16]; for (int y = 0; y < H; y++) { const B16 *r[3][2]; for (int k = 0; k < 3; k++) r[k][0] = b1.linha(y + k - 1); d0.faz(r, 0, saida); float *o = X + size_t(y) * LW * 3; for (int x = 0; x < W; x += 16) { const int nx = std::min(16, LW - x); const float *s = saida + x * 16; for (int i = 0; i < 16; i++) for (int k = 0; k < 3; k++) t[k][i] = s[i * 16 + k]; for (int k = 0; k < 3; k++) _mm512_store_ps(t[k], _mm512_mul_ps(upu(_mm512_mul_ps(_mm512_min_ps(S(YM), _mm512_max_ps(S(0), _mm512_load_ps(t[k]))), S(in))), S(ie))); for (int i = 0; i < nx; i++) for (int k = 0; k < 3; k++) o[(x + i) * 3 + k] = t[k][i]; } }
    if (!vn) _tile_release(); }
};
inline const B16 *No::linha(int y) { if (y < 0 || y >= h) return R->zero + c; while (feito <= y) { if (this == &R->e) R->entrada(feito); else calc(feito); feito++; } return d + (y % K) * st + c; }
inline void No::calc(int y) { CRO(id);
  auto fontes = [&](int yy, const B16 *r[3][2]) { for (int k = 0; k < 3; k++) { int q = yy + k - 1, H2 = a->h * (a->dob ? 2 : 1); r[k][0] = q < 0 || q >= H2 ? R->zero + a->c : a->linha(a->dob ? q >> 1 : q); if (b) r[k][1] = q < 0 || q >= b->h ? R->zero + b->c : b->linha(q); } };
  const B16 *r[3][2]; B16 *o = d + (y % K) * st + c; if (pos == METADE) { B16 *t0 = R->tmp, *t1 = R->tmp + size_t(R->W + 2) * 256; a->linha(std::min(a->h - 1, y * 2 + 2)); fontes(y * 2, r); faz(r, t0, 0); fontes(y * 2 + 1, r); faz(r, t1, 0); for (int x = 0; x < w; x++) for (int i = 0; i < c; i += 32) _mm512_store_si512(o + x * c + i, _mm512_max_epi16(_mm512_max_epi16(_mm512_load_si512(t0 + x * 2 * c + i), _mm512_load_si512(t0 + (x * 2 + 1) * c + i)), _mm512_max_epi16(_mm512_load_si512(t1 + x * 2 * c + i), _mm512_load_si512(t1 + (x * 2 + 1) * c + i)))); } else { fontes(y, r); faz(r, o, 0); } }
// inteiros: NP pontos por vez, 16 saídas por registro (NB registros), um par de entradas por instrução
template <int NP, int NB> __attribute__((noinline)) void No::nucleo(const B16 *const r[3][2], int x, int oc, B16 *o, float *of) {
  const ptrdiff_t ca = a->c, cb = b ? b->c : 0, np = pa + pb; const int16_t *q0 = &Q[size_t(oc) * 9 * np * 32]; const ptrdiff_t dq = NB > 1 ? ptrdiff_t(9) * np * 32 : 0;
#define DOZE(F) F(0) F(1) F(2) F(3) F(4) F(5) F(6) F(7) F(8) F(9) F(10) F(11)
#define ZER(n) __m512i a##n = _mm512_setzero_si512(), b##n = a##n;
#define PAR(n) { const __m512i e = _mm512_set1_epi32(*(const int *)(s + n * c)); a##n = _mm512_dpwssds_epi32(a##n, w0, e); if (NB > 1) b##n = _mm512_dpwssds_epi32(b##n, w1, e); }
#define GUA(n) A[0][n] = a##n; if (NB > 1) A[1][n] = b##n;
  __m512i A[2][12]; { DOZE(ZER) for (int k = 0; k < 3; k++) for (int l = 0; l < 3; l++) for (int f = 0; f < (pb ? 2 : 1); f++) { const ptrdiff_t c = f ? cb : ca; const B16 *s = r[k][f] + ptrdiff_t(x + l - 1) * c; const int16_t *q9 = q0 + (f ? pb : pa) * 32; do { const __m512i w0 = _mm512_loadu_si512(q0), w1 = _mm512_loadu_si512(q0 + dq); DOZE(PAR) q0 += 32; s += 2; } while (q0 < q9); } DOZE(GUA) }
  for (int n = 0; n < NP; n++) { __m512 v0 = _mm512_fmadd_ps(_mm512_cvtepi32_ps(A[0][n]), _mm512_load_ps(fat + oc * 16), _mm512_load_ps(bq + oc * 16)); if (of) { _mm512_storeu_ps(of + (x + n) * 16, _mm512_max_ps(_mm512_setzero_ps(), v0)); continue; }
    const __m512i z = _mm512_setzero_si512(); __m512i i1 = NB > 1 ? _mm512_max_epi32(z, _mm512_cvtps_epi32(_mm512_fmadd_ps(_mm512_cvtepi32_ps(A[NB - 1][n]), _mm512_load_ps(fat + oc * 16 + 16), _mm512_load_ps(bq + oc * 16 + 16)))) : z;
    const __m512i v = _mm512_inserti64x4(_mm512_castsi256_si512(_mm512_cvtsepi32_epi16(_mm512_max_epi32(z, _mm512_cvtps_epi32(v0)))), _mm512_cvtsepi32_epi16(i1), 1);
    if (pos == DOBRO) { _mm512_store_si512(o + size_t(x + n) * 2 * c + oc * 16, v); _mm512_store_si512(o + (size_t(x + n) * 2 + 1) * c + oc * 16, v); } else _mm512_store_si512(o + size_t(x + n) * c + oc * 16, v); } }
inline void No::fazI(const B16 *const r[3][2], B16 *o, float *of) { const int ww = pos == METADE ? w * 2 : w; for (int x0 = 0; x0 < ww; x0 += 12) { const int x = std::min(x0, ww - 12); if (nb == 1) nucleo<12, 1>(r, x, 0, o, of); else for (int oc = 0; oc < nb; oc += 2) nucleo<12, 2>(r, x, oc, o, of); } }
inline void No::faz(const B16 *const r[3][2], B16 *o, float *of) {
  if (R->vn) return fazI(r, o, of);
  const int ww = pos == METADE ? w * 2 : w, ca = a->c, cb = b ? b->c : 0, na = ca / 32, nt = na + cb / 32; alignas(64) float t[4][256]; const __m512 z = _mm512_setzero_ps(); CRO(id); asm volatile("" ::: "memory");
  for (int x0 = 0; x0 < ww; x0 += 32) { int x = std::min(x0, ww - 32); for (int oc = 0; oc < nb; oc += 2) { _tile_zero(0); _tile_zero(1); const bool dois = nb > 1; if (dois) { _tile_zero(2); _tile_zero(3); } const B16 *p0 = P + size_t(oc) * 9 * nt * 512, *p1 = p0 + size_t(9) * nt * 512;
      for (int k = 0; k < 3; k++) for (int l = 0; l < 3; l++) for (int i = 0; i < nt; i++, p0 += 512, p1 += 512) { const int q = i >= na, cc = q ? cb : ca; const B16 *s = r[k][q] + ptrdiff_t(x + l - 1) * cc + (q ? i - na : i) * 32; _tile_loadd(4, s, cc * 2); _tile_loadd(5, s + 16 * cc, cc * 2); _tile_loadd(6, p0, 64); _tile_dpbf16ps(0, 4, 6); _tile_dpbf16ps(1, 5, 6); if (dois) { _tile_loadd(7, p1, 64); _tile_dpbf16ps(2, 4, 7); _tile_dpbf16ps(3, 5, 7); } }
      _tile_stored(0, t[0], 64); _tile_stored(1, t[1], 64); __m512 b0 = _mm512_load_ps(bias + oc * 16); if (of) { for (int i = 0; i < 32; i++) _mm512_store_ps(of + (x + i) * 16, _mm512_max_ps(z, _mm512_add_ps(b0, _mm512_load_ps(t[0] + i * 16)))); continue; }
      _tile_stored(2, t[2], 64); _tile_stored(3, t[3], 64); __m512 b1 = _mm512_load_ps(bias + oc * 16 + 16); for (int i = 0; i < 32; i++) { __m512i v = (__m512i)_mm512_cvtne2ps_pbh(_mm512_max_ps(z, _mm512_add_ps(b1, _mm512_load_ps(t[2] + i * 16))), _mm512_max_ps(z, _mm512_add_ps(b0, _mm512_load_ps(t[0] + i * 16)))); if (pos == DOBRO) { _mm512_store_si512(o + size_t(x + i) * 2 * c + oc * 16, v); _mm512_store_si512(o + (size_t(x + i) * 2 + 1) * c + oc * 16, v); } else _mm512_store_si512(o + size_t(x + i) * c + oc * 16, v); } } } }
}
