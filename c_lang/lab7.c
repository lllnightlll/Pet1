/*
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <errno.h>
#include <fcntl.h>
#include <mqueue.h>
#define QNAME "/lab7mq"
#define MSGSIZE 64
static void die(const char *what)
{
    perror(what);
    exit(1);
}
static void drop_old(void)
{
    if (mq_unlink(QNAME) == -1 && errno != ENOENT)
        die("mq_unlink");
}
static void show_attr(mqd_t mq, const char *tag)
{
    struct mq_attr a;
    if (mq_getattr(mq, &a) == -1)
        die("mq_getattr");
    printf("%s: maxmsg=%ld msgsize=%ld curmsgs=%ld sendwait=%ld recvwait=%ld\n",
             tag, a.mq_maxmsg, a.mq_msgsize, a.mq_curmsgs,
             a.mq_sendwait, a.mq_recvwait);
    fflush(stdout);
}
static void send_text(mqd_t mq, const char *text, unsigned prio)
{
    if (mq_send(mq, text, strlen(text) + 1, prio) == -1)
        die("mq_send");
}
static void recv_text(mqd_t mq)
{
    char buf[MSGSIZE];
    unsigned prio = 0;
    ssize_t n;
    n = mq_receive(mq, buf, sizeof(buf), &prio);
    if (n == -1)
        die("mq_receive");
    printf("recv %ld bytes, prio %u: %s\n", (long)n, prio, buf);
    fflush(stdout);
}
int main(int argc, char **argv)
{
    mqd_t mq;
    if (argc != 2) {
        fprintf(stderr, "usage: %s send|recv|empty|fill|take|clean\n", argv[0]);
        return 1;
    }
    if (strcmp(argv[1], "clean") == 0) {
        drop_old();
        printf("clean: %s removed\n", QNAME);
        return 0;
    }
    if (strcmp(argv[1], "send") == 0) {
        mq = open_queue(O_CREAT | O_WRONLY, 4);
        show_attr(mq, "before send");
        send_text(mq, "hello from creator", 0);
        show_attr(mq, "after send");
        if (mq_close(mq) == -1)
            die("mq_close");
        printf("send: closed, message stays in the queue\n");
        return 0;
    }
    if (strcmp(argv[1], "recv") == 0) {
        mq = open_queue(O_RDONLY, 4);
        show_attr(mq, "before recv");
        printf("recv: waiting\n");
        fflush(stdout);
        recv_text(mq);
        show_attr(mq, "after recv");
        if (mq_close(mq) == -1)
            die("mq_close");
        if (mq_unlink(QNAME) == -1)
            die("mq_unlink");
        printf("recv: closed and unlinked\n");
        return 0;
    }
    if (strcmp(argv[1], "empty") == 0) {
        drop_old();
        mq = open_queue(O_CREAT | O_RDWR, 4);
        show_attr(mq, "empty");
        if (mq_close(mq) == -1)
            die("mq_close");
        printf("empty: queue exists, no messages\n");
        return 0;
    }
    if (strcmp(argv[1], "fill") == 0) {
        drop_old();
        mq = open_queue(O_CREAT | O_WRONLY, 1);
        send_text(mq, "slot-1", 0);
        show_attr(mq, "full");
        printf("fill: second send will block\n");
        fflush(stdout);
        send_text(mq, "slot-2", 1);
        printf("fill: second send finished\n");
        if (mq_close(mq) == -1)
            die("mq_close");
        return 0;
    }
    if (strcmp(argv[1], "take") == 0) {
        mq = open_queue(O_RDONLY, 1);
        recv_text(mq);
        show_attr(mq, "after take");
        if (mq_close(mq) == -1)
            die("mq_close");
        return 0;
    }
    fprintf(stderr, "unknown mode\n");
    return 1;
}
*/