/* 判题驱动（只读）：用驱动自带的只读串行参考实现，逐像素检查学员的 render_serial 和 render_parallel。
 * 学员文件必须提供：
 *   void render_serial(int,int,int,int,int*)   —— 可直接给串行实现
 *   void render_parallel(int,int,int,int,int*) —— 要求用 OpenMP 并行
 * 用法：不带参数时跑内置的几组尺寸/线程数；带 4 个参数 W H max_iter threads 时只跑这一组。
 * 通过 = 输出 ALL TESTS PASSED 且退出码 0。 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void render_serial(int width, int height, int max_iter, int num_threads, int *out);
void render_parallel(int width, int height, int max_iter, int num_threads, int *out);

/* 驱动自带的参考实现（与题面约定一致），学员改不到 */
static void reference_render(int W, int H, int max_iter, int *out) {
    for (int r = 0; r < H; ++r) {
        for (int c = 0; c < W; ++c) {
            double cr = -2.5 + 3.5 * c / W;
            double ci = -1.0 + 2.0 * r / H;
            double zr = 0.0, zi = 0.0;
            int it = 0;
            while (it < max_iter && zr * zr + zi * zi <= 4.0) {
                double nr = zr * zr - zi * zi + cr;
                zi = 2.0 * zr * zi + ci;
                zr = nr;
                ++it;
            }
            out[r * W + c] = it;
        }
    }
}

static int check(int W, int H, int max_iter, int threads) {
    size_t n = (size_t)W * H;
    int *ref = malloc(n * sizeof(int));
    int *ser = malloc(n * sizeof(int));
    int *got = malloc(n * sizeof(int));
    memset(ser, 0xAB, n * sizeof(int));
    memset(got, 0xCD, n * sizeof(int));
    reference_render(W, H, max_iter, ref);
    render_serial(W, H, max_iter, 1, ser);
    render_parallel(W, H, max_iter, threads, got);
    int ok = 1;
    if (memcmp(ref, ser, n * sizeof(int)) != 0) {
        printf("render_serial differs from the reference (W=%d H=%d max_iter=%d)\n", W, H, max_iter);
        ok = 0;
    }
    if (memcmp(ref, got, n * sizeof(int)) != 0) {
        printf("render_parallel differs from the reference (W=%d H=%d max_iter=%d threads=%d)\n", W, H, max_iter, threads);
        ok = 0;
    }
    free(ref);
    free(ser);
    free(got);
    return ok;
}

int main(int argc, char **argv) {
    if (argc == 5) {
        int W = atoi(argv[1]), H = atoi(argv[2]), it = atoi(argv[3]), th = atoi(argv[4]);
        if (W <= 0 || H <= 0 || it <= 0 || th <= 0) {
            printf("bad arguments\n");
            return 2;
        }
        if (!check(W, H, it, th)) return 1;
        printf("ALL TESTS PASSED\n");
        return 0;
    }
    struct { int w, h, it, th; } cases[] = {
        {32, 24, 64, 1},
        {48, 32, 128, 4},
        {64, 48, 256, 8},
        {100, 70, 512, 3},   /* 线程数不整除高度，考察调度的正确性 */
    };
    for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
        if (!check(cases[i].w, cases[i].h, cases[i].it, cases[i].th)) {
            printf("FAIL case %d\n", (int)i);
            return 1;
        }
    }
    printf("ALL TESTS PASSED\n");
    return 0;
}
