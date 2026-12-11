#include <stdio.h>
struct Iv { int id, start, end; };
int main(void) {
    int k, n;
    if (scanf("%d %d", &k, &n) != 2) return 0;
    struct Iv a[256];
    for (int i = 0; i < n; i++) scanf("%d %d %d", &a[i].id, &a[i].start, &a[i].end);
    /* TODO: 线性扫描寄存器分配。 */
    for (int i = 0; i < n; i++) printf("%d -> TODO\n", a[i].id);
    return 0;
}
