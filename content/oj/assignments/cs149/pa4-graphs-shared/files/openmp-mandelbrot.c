/* OpenMP Mandelbrot——学员文件：实现 render_parallel（结果必须与串行版逐像素一致）。
 * 编译带 -fopenmp（判题自动加）；可以包含 <omp.h> 使用 OpenMP 运行时。 */
#include <omp.h>

void render_serial(int width, int height, int max_iter, int num_threads, int *out) {
    (void)num_threads;
    for (int r = 0; r < height; ++r) {
        for (int c = 0; c < width; ++c) {
            double cr = -2.5 + 3.5 * c / width;
            double ci = -1.0 + 2.0 * r / height;
            double zr = 0.0, zi = 0.0;
            int it = 0;
            while (it < max_iter && zr * zr + zi * zi <= 4.0) {
                double nr = zr * zr - zi * zi + cr;
                zi = 2.0 * zr * zi + ci;
                zr = nr;
                ++it;
            }
            out[r * width + c] = it;
        }
    }
}

void render_parallel(int width, int height, int max_iter, int num_threads, int *out) {
    /* TODO: 把上面的行循环用 #pragma omp parallel for 并行化（线程数用 num_threads）。
     * 行与行之间没有依赖，不需要任何同步。 */
    (void)width; (void)height; (void)max_iter; (void)num_threads; (void)out;
}
