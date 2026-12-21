/*
#include <stdio.h>
#include <pthread.h>
#include <unistd.h>
#define N 4

int data_ready = 0;
int sample = 0;
pthread_mutex_t mutex = PTHREAD_MUTEX_INITIALIZER;
pthread_cond_t condvar = PTHREAD_COND_INITIALIZER;

void *consumer(void *p)
{
    int got;

    (void)p;
    printf("Это поток-потребитель...\n");
    fflush(stdout);
    for (got = 0; got < N; got++) {
        pthread_mutex_lock(&mutex);
        while (!data_ready) {
            pthread_cond_wait(&condvar, &mutex);
        }
        printf("Потребитель: получил данные от производителя %d\n", sample);
        fflush(stdout);
        data_ready = 0;
        pthread_cond_signal(&condvar);
        pthread_mutex_unlock(&mutex);
    }
    return NULL;
}

void *producer(void *p)
{
   int i;
   (void)p;
   printf("Это поток-производитель...\n");
   fflush(stdout);
   for (i = 1; i <= N; i++) {
       sleep(1);
       printf("Производитель: получил данные от h/w\n");
       fflush(stdout);
       pthread_mutex_lock(&mutex);
       while (data_ready) {
           pthread_cond_wait(&condvar, &mutex);
       }
       sample = i;
       data_ready = 1;
       pthread_cond_signal(&condvar);
       pthread_mutex_unlock(&mutex);
   }
   return NULL;
}

int main(void)
{
    pthread_t th_prod, th_cons;
    printf("Начало примера с производителем и потребителем...\n");
    fflush(stdout);
    pthread_create(&th_prod, NULL, producer, NULL);
    pthread_create(&th_cons, NULL, consumer, NULL);
    pthread_join(th_prod, NULL);
}
*/