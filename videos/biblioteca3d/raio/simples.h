// SIMPLES: o mesmo acabamento de `acaba.h` para processador comum (sem AVX-512): memória entre quadros, cor final (tabela AgX) e JPEG. A limpeza fica com o OIDN.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
namespace limpa { struct Rede { bool ok = false; bool abre(int, int, const char *) { return false; } void roda(const float *, const float *, const float *, float *) {} }; }
namespace acaba {
typedef const float *CF;
struct Fim {
  int W, H; CF LUT; std::vector<unsigned char> rgb, jpg; std::vector<float> lin;
  static void junta(void *c, void *d, int n) { auto *v = (std::vector<unsigned char> *)c; v->insert(v->end(), (unsigned char *)d, (unsigned char *)d + n); }
  void abre(int w, int h, CF lut) { W = w; H = h; LUT = lut; rgb.resize(size_t(w) * h * 3); lin.resize(size_t(w) * 3); }
  bool grava(CF X, float expo, const std::string &arq) {
    const float k = powf(2, expo); for (int y = 0; y < H; y++) { CF L = X + size_t(y) * W * 3; float *z = &lin[0]; unsigned char *o = &rgb[size_t(y) * W * 3];
      for (int i = 0; i < W * 3; i++) z[i] = std::max(0.f, std::min(46.999f, (logf(std::max(1e-7f, L[i] * k)) * 1.4426950409f + 12) * (47 / 20.f)));
      for (int x = 0; x < W; x++) { int n[3]; float f[3]; for (int j = 0; j < 3; j++) n[j] = (int)z[x * 3 + j], f[j] = z[x * 3 + j] - n[j]; CF p = LUT + ((n[2] * 48 + n[1]) * 48 + n[0]) * 3; for (int j = 0; j < 3; j++) { auto l = [&](int d) { return p[d + j] * (1 - f[0]) + p[d + 3 + j] * f[0]; }; float v = (l(0) * (1 - f[1]) + l(144) * f[1]) * (1 - f[2]) + (l(6912) * (1 - f[1]) + l(7056) * f[1]) * f[2]; o[x * 3 + j] = (unsigned char)(std::min(1.f, std::max(0.f, v)) * 255 + .5f); } } }
    jpg.clear(); stbi_write_jpg_to_func(junta, &jpg, W, H, 3, rgb.data(), 95); std::string t = arq + ".tmp"; FILE *a = fopen(t.c_str(), "wb"); if (!a) return false; bool ok = fwrite(jpg.data(), 1, jpg.size(), a) == jpg.size(); ok = !fclose(a) && ok; return ok && !rename(t.c_str(), arq.c_str()); }
};
struct Olho { float p[3], r[3], u[3], f[3], tn; };                                          // mesma conta de acaba::soma, ponto por ponto
static void soma(int W, int H, CF X, CF hc, CF hp, CF hk, CF pa, const unsigned char *TI, const Olho &C, float pix, float MEMO, float *sc, float *sk) {
  const int F = W * 3; std::vector<float> lo(size_t(F) * 5), hi(size_t(F) * 5), l(F), h(F); const float ax = .5f * W / C.tn;
  auto linha = [&](int y) { CF x = X + size_t(y) * F; float *a = &lo[size_t(y % 5) * F], *b = &hi[size_t(y % 5) * F]; for (int p = 0; p < W; p++) for (int k = 0; k < 3; k++) { float m = 1e9f, n = -1e9f; for (int j = -2; j <= 2; j++) { float v = x[std::min(W - 1, std::max(0, p + j)) * 3 + k]; m = std::min(m, v); n = std::max(n, v); } a[p * 3 + k] = m; b[p * 3 + k] = n; } };
  linha(0); if (H > 1) linha(1); for (int y = 0; y < H; y++) { if (y + 2 < H) linha(y + 2);
    for (int i = 0; i < F; i++) { float m = 1e9f, n = -1e9f; for (int j = -2; j <= 2; j++) { int q = std::min(H - 1, std::max(0, y + j)) % 5; m = std::min(m, lo[size_t(q) * F + i]); n = std::max(n, hi[size_t(q) * F + i]); } float f = .05f * (m + n) + 1e-4f; l[i] = m - f; h[i] = n + f; }
    for (int x = 0; x < W; x++) { const size_t i = size_t(y) * W + x; CF p = pa + i * 3; const float e[3] = {p[0] - C.p[0], p[1] - C.p[1], p[2] - C.p[2]}; auto d = [&](CF a) { return e[0] * a[0] + e[1] * a[1] + e[2] * a[2]; }; const float z = d(C.f), u = d(C.r) / z * ax + .5f * W - .5f, v = .5f * H - .5f - d(C.u) / z * ax; sk[i] = 1; for (int k = 0; k < 3; k++) sc[i * 3 + k] = X[i * 3 + k]; if (!(z >= .01f) || !(u >= 1 && v >= 1 && u < W - 2 && v < H - 2)) continue;
      const int x0 = u, y0 = v; const float fx = u - x0, fy = v - y0; const bool fio = TI[i] == 1 || TI[i] == 2; float tol = z * pix * (fio ? 14 : 5) + .0008f, w = 0, k = 0; tol *= tol; for (int j = 0; j < 4; j++) { size_t q = size_t(y0 + (j >> 1)) * W + x0 + (j & 1); float a = hp[q * 3] - p[0], b = hp[q * 3 + 1] - p[1], c = hp[q * 3 + 2] - p[2], g = (a * a + b * b + c * c > tol ? 0.f : 1.f) * ((j & 1) ? fx : 1 - fx) * ((j >> 1) ? fy : 1 - fy); w += g; k += hk[q] * g; } if (w < .5f) continue; k = std::min(fio ? std::min(4.f, MEMO) : MEMO, k / w + 1); sk[i] = k;
      auto cr = [](float t, float *o) { o[0] = -.5f * t + t * t - .5f * t * t * t; o[1] = 1 - 2.5f * t * t + 1.5f * t * t * t; o[2] = .5f * t + 2 * t * t - 1.5f * t * t * t; o[3] = -.5f * t * t + .5f * t * t * t; }; float a[4], b[4]; cr(fx, a); cr(fy, b);
      for (int c = 0; c < 3; c++) { float r = 0; for (int j = 0; j < 4; j++) { CF q = hc + (size_t(y0 + j - 1) * W + x0 - 1) * 3 + c; r += (q[0] * a[0] + q[3] * a[1] + q[6] * a[2] + q[9] * a[3]) * b[j]; } r = std::min(h[x * 3 + c], std::max(l[x * 3 + c], r)); sc[i * 3 + c] = r + (X[i * 3 + c] - r) / k; } } } }
}
