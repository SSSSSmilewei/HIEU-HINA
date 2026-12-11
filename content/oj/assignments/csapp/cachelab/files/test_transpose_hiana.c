/*
 * HIANA Cache Lab Part B 判题驱动（只读）。用法：./main [alt]
 *   默认种子生成数据；带 alt 参数换一个种子（隐藏用例用）。
 *
 * 检查：
 *   1. 32×32、64×64、61×67 三种尺寸的转置正确性（数据按种子生成）；
 *   2. 512×512 上学员实现与内置朴素实现各计时，分块实现必须不超过朴素版的 75%
 *      （正确分块约 25–45%），通过打印 speedup pass，否则 speedup fail。
 *      小尺寸全部塞进 L1 缓存看不出分块收益，所以计时用放不进 L2 的 512×512。
 * 输出（全部正确时）：
 *   correct ok
 *   speedup pass
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

void transpose_submit(int M, int N, int A[N][M], int B[M][N]);

static void fill(int M, int N, int (*A)[M], unsigned seed) {
  unsigned s = seed;
  for (int i = 0; i < N; i++)
    for (int j = 0; j < M; j++) {
      s = s * 1664525u + 1013904223u;
      A[i][j] = (int)(s >> 16);
    }
}

static void naive(int M, int N, int (*A)[M], int (*B)[N]) {
  for (int i = 0; i < N; i++)
    for (int j = 0; j < M; j++)
      B[j][i] = A[i][j];
}

static double now_ms(void) {
  struct timespec ts;
  clock_gettime(CLOCK_MONOTONIC, &ts);
  return ts.tv_sec * 1000.0 + ts.tv_nsec / 1e6;
}

static int check_one(int M, int N, unsigned seed) {
  int (*A)[M] = malloc((size_t)N * sizeof(*A));
  int (*B)[N] = malloc((size_t)M * sizeof(*B));
  int (*Bref)[N] = malloc((size_t)M * sizeof(*Bref));
  if (!A || !B || !Bref) exit(2);
  fill(M, N, A, seed);
  naive(M, N, A, Bref);
  memset(B, 0, (size_t)M * sizeof(*B));
  transpose_submit(M, N, A, B);
  int ok = 1;
  for (int i = 0; i < M && ok; i++)
    for (int j = 0; j < N; j++)
      if (B[i][j] != Bref[i][j]) {
        ok = 0;
        break;
      }
  free(A);
  free(B);
  free(Bref);
  return ok;
}

int main(int argc, char **argv) {
  unsigned seed = (argc > 1 && !strcmp(argv[1], "alt")) ? 0xC0FFEEu : 0x1234u;
  int ok = 1;
  if (!check_one(32, 32, seed)) {
    printf("correct fail 32x32\n");
    ok = 0;
  }
  if (!check_one(64, 64, seed ^ 0x55)) {
    printf("correct fail 64x64\n");
    ok = 0;
  }
  if (!check_one(61, 67, seed ^ 0xAA)) {
    printf("correct fail 61x67\n");
    ok = 0;
  }
  if (!ok) return 1;
  printf("correct ok\n");

  /* 耗时比：512×512，各跑 3 轮取最快 */
  {
    const int M = 512, N = 512;
    int (*A)[M] = malloc((size_t)N * sizeof(*A));
    int (*B)[N] = malloc((size_t)M * sizeof(*B));
    if (!A || !B) exit(2);
    fill(M, N, A, seed ^ 0x99);
    double t_naive = 1e9, t_stud = 1e9;
    for (int r = 0; r < 3; r++) {
      double t0 = now_ms();
      naive(M, N, A, B);
      double d = now_ms() - t0;
      if (d < t_naive) t_naive = d;
      t0 = now_ms();
      transpose_submit(M, N, A, B);
      d = now_ms() - t0;
      if (d < t_stud) t_stud = d;
    }
    if (t_naive <= 0) t_naive = 0.001;
    if (t_stud <= t_naive * 0.75)
      printf("speedup pass\n");
    else
      printf("speedup fail\n");
  }
  return 0;
}
