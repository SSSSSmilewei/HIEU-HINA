/*
 * HIANA 并发实验判题驱动（只读）。8 线程银行转账 + 1 生产者 3 消费者有界队列。
 * 输出（全部正确时，由参考解实跑出期望）：
 *   bank <b0> <b1> <b2> <b3>
 *   queue sum=500500 count=1000
 */
#include <pthread.h>
#include <stdio.h>
#include <stdlib.h>

#define NACCTS 4
#define NTHREADS 8
#define NTRANS 10000
#define NITEMS 1000
#define QCAP 8

void bank_init(int naccounts);
void bank_transfer(int from, int to, long amount);
long bank_balance(int account);
void queue_init(int capacity);
void queue_put(int value);
int queue_get(void);
void queue_close(void);

static unsigned lcg(unsigned *s) { return *s = *s * 1664525u + 1013904223u; }

static void *bank_worker(void *argp) {
  unsigned seed = (unsigned)(size_t)argp * 2654435761u + 1u;
  for (int i = 0; i < NTRANS; i++) {
    unsigned r = lcg(&seed);
    int from = (r >> 8) % NACCTS;
    int to = (r >> 20) % NACCTS;
    if (from == to) continue;
    bank_transfer(from, to, (long)((r & 0xF) + 1));
  }
  return NULL;
}

static long expected[NACCTS];
static int q_sum_total, q_count_total;
static pthread_mutex_t agg_mu = PTHREAD_MUTEX_INITIALIZER;

static void *producer(void *unused) {
  (void)unused;
  for (int i = 1; i <= NITEMS; i++)
    queue_put(i);
  queue_close();
  return NULL;
}

static void *consumer(void *unused) {
  (void)unused;
  long sum = 0;
  int count = 0, v;
  while ((v = queue_get()) != -1) {
    sum += v;
    count++;
  }
  pthread_mutex_lock(&agg_mu);
  q_sum_total += (int)sum;
  q_count_total += count;
  pthread_mutex_unlock(&agg_mu);
  return NULL;
}

int main(void) {
  /* ---- 1. 银行 ---- */
  bank_init(NACCTS);
  pthread_t th[NTHREADS];
  for (long i = 0; i < NTHREADS; i++)
    pthread_create(&th[i], NULL, bank_worker, (void *)i);
  for (int i = 0; i < NTHREADS; i++)
    pthread_join(th[i], NULL);
  for (int i = 0; i < NACCTS; i++)
    expected[i] = bank_balance(i);

  /* 顺序模拟同样 8 份操作序列，算出理论余额 */
  long bal[NACCTS];
  for (int i = 0; i < NACCTS; i++) bal[i] = 1000;
  for (long t = 0; t < NTHREADS; t++) {
    unsigned seed = (unsigned)t * 2654435761u + 1u;
    for (int i = 0; i < NTRANS; i++) {
      unsigned r = lcg(&seed);
      int from = (r >> 8) % NACCTS;
      int to = (r >> 20) % NACCTS;
      if (from == to) continue;
      long amt = (long)((r & 0xF) + 1);
      bal[from] -= amt;
      bal[to] += amt;
    }
  }
  int bad = 0;
  for (int i = 0; i < NACCTS; i++)
    if (expected[i] != bal[i]) bad = 1;
  if (bad) {
    printf("bank mismatch: got");
    for (int i = 0; i < NACCTS; i++) printf(" %ld", expected[i]);
    printf(" want");
    for (int i = 0; i < NACCTS; i++) printf(" %ld", bal[i]);
    printf("\n");
    return 1;
  }
  printf("bank");
  for (int i = 0; i < NACCTS; i++) printf(" %ld", expected[i]);
  printf("\n");

  /* ---- 2. 有界队列 ---- */
  queue_init(QCAP);
  pthread_t prod, cons[3];
  pthread_create(&prod, NULL, producer, NULL);
  for (int i = 0; i < 3; i++)
    pthread_create(&cons[i], NULL, consumer, NULL);
  pthread_join(prod, NULL);
  for (int i = 0; i < 3; i++)
    pthread_join(cons[i], NULL);
  if (q_sum_total != NITEMS * (NITEMS + 1) / 2 || q_count_total != NITEMS) {
    printf("queue mismatch: sum=%d count=%d\n", q_sum_total, q_count_total);
    return 1;
  }
  printf("queue sum=%d count=%d\n", q_sum_total, q_count_total);
  return 0;
}
