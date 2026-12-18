#ifndef MDK_MESSAGE_H
#define MDK_MESSAGE_H

#pragma pack(1)
typedef struct {
    float time;
    int type;
    char *msg;
} MQ;

typedef struct {
    char lines[2][36];
    int type, nlines;
    float time, zoomtime;
    int mq_read_idx, mq_write_idx;
    MQ queue[4];
} MESSAGES;
#pragma pack()

/* The queue and display state share a single 144-byte record. */
extern MESSAGES msg;

#endif
