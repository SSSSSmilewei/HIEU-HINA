#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <string.h>
#include <time.h>
#include "transpose.h"

double benchmark(int *A, int *B, int n, int blocksize,
    void (*transpose)(int, int, int*, int*), char *description) {

    int i, j;

    /* initialize A,B to random integers */
    srand48( time( NULL ) );
    for( i = 0; i < n*n; i++ ) A[i] = lrand48( );
    for( i = 0; i < n*n; i++ ) B[i] = lrand48( );

    /* measure performance */
    struct timeval start, end;

    gettimeofday( &start, NULL );
    transpose( n, blocksize, B, A );
    gettimeofday( &end, NULL );

    double seconds = (end.tv_sec - start.tv_sec) +
        1.0e-6 * (end.tv_usec - start.tv_usec);

    /* check correctness */
    for( i = 0; i < n; i++ ) {
        for( j = 0; j < n; j++ ) {
            if( B[j+i*n] != A[i+j*n] ) {
                printf("Error!!!! Transpose does not result in correct answer!!\n");
                exit( -1 );
            }
        }
    }
    
    return seconds*1e3;
}

int main( int argc, char **argv ) {

    /* Adapted by the HINA Association for in-site grading:
       1. n/blocksize can be given as argv[1]/argv[2] so the grader can add a
          ragged-edge case (n not a multiple of blocksize).
       2. Default n lowered 12000 -> 10000: the official size needs ~1.15 GB,
          over the in-site sandbox memory budget.
       3. The official absolute speedup gate ((time1 - time2) < 250 ms) was
          calibrated on slower hardware; on the grader host the naive version
          already runs ~270 ms, so the absolute gate is unreachable. Replaced
          with a relative gate: blocked must take at most 75% of naive
          (a correct 80x80 blocking takes ~40%). Correctness checks unchanged. */
    int n = (argc > 1) ? atoi(argv[1]) : 10000;
    int blocksize = (argc > 2) ? atoi(argv[2]) : 80;

    /* allocate an n*n block of integers for the matrices */
    int *A = (int*)malloc( n*n*sizeof(int) );
    int *B = (int*)malloc( n*n*sizeof(int) );

    /* run tests */
    double time1 = benchmark(A, B, n, blocksize, transpose_naive, "naive transpose");
    double time2 = benchmark(A, B, n, blocksize, transpose_blocking, "transpose with blocking");

    /* release resources */
    free( A );
    free( B );

    printf("testing n = %d, blocksize = %d\n", n, blocksize);
    printf("naive: %g milliseconds\n", time1);
    printf("student: %g milliseconds\n", time2);
    if (argc <= 1 && time2 > time1 * 0.75) {  /* speed gate only on the default case; extra argv cases focus on correctness */
        printf("insufficient speedup\n");
        return -1;
    }
    printf("Speedup sufficient\n");
    return 0;
}
