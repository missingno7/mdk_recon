/* Inferred path: main/message.c. */
#include "gf_text.h"

extern int stereo, stereo_eye;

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

#define ZOOM_TIME 0.5
#define ZOOM_IN 1
#define PRIORITY 2

int GenerateMessage(char *messid, int messagetype, float time)
{
    MQ *m;
    if (messagetype & PRIORITY) {
        msg.mq_read_idx = (msg.mq_read_idx - 1) & 3;
        m = &msg.queue[msg.mq_read_idx];
    } else {
        m = &msg.queue[msg.mq_write_idx];
    }
    m->msg = gf_text_find(messid);
    if (!m->msg)
        return 0;
    m->type = messagetype;
    m->time = time;
    if (!(messagetype & PRIORITY))
        msg.mq_write_idx = (msg.mq_write_idx + 1) & 3;
    return 1;
}

void HandleMessages(int draw)
{
    MQ *nextmsg = 0;
    float time;

    /* Advance the display timer faster when another message is waiting. */
    if (msg.mq_read_idx != msg.mq_write_idx) {
        nextmsg = &msg.queue[msg.mq_read_idx];
        time = g_timing.g_frame_dt * 2.0;
    } else {
        time = g_timing.g_frame_dt;
    }

    if (msg.time != 0.0) {
        if ((msg.type & ZOOM_IN) && msg.zoomtime != ZOOM_TIME) {
            if (draw) {
                float f = msg.zoomtime * 2.0;
                if (msg.nlines == 1) {
                    gf_text_bigcen_zoom(0, 120, msg.lines[0], f);
                } else {
                    gf_text_bigcen_zoom(0, 120 - f * 15, msg.lines[0], f);
                    gf_text_bigcen_zoom(0, 120 + f * 15, msg.lines[1], f);
                }
            }
            if (!stereo_eye || !stereo) {
                msg.zoomtime += g_timing.g_frame_dt;
                if (msg.zoomtime > ZOOM_TIME)
                    msg.zoomtime = ZOOM_TIME;
            }
        } else {
            if (draw) {
                if (stereo) {
                    if (msg.nlines == 1)
                        gf_text_bigcen_zoom(0, 120, msg.lines[0], 1);
                    else {
                        gf_text_bigcen_zoom(0, 105, msg.lines[0], 1);
                        gf_text_bigcen_zoom(0, 135, msg.lines[1], 1);
                    }
                } else {
                    if (msg.nlines == 1)
                        gf_text_bigcen(0, 120, msg.lines[0]);
                    else {
                        gf_text_bigcen(0, 105, msg.lines[0]);
                        gf_text_bigcen(0, 135, msg.lines[1]);
                    }
                }
            }
            if (!stereo_eye || !stereo) {
                msg.time -= time;
                if (msg.time < 0.0)
                    msg.time = 0;
            }
        }
    } else if (msg.zoomtime != 0.0) {
        if (draw) {
            float f = msg.zoomtime * 2.0;
            if (msg.nlines == 1) {
                gf_text_bigcen_zoom(0, 120, msg.lines[0], f);
            } else {
                gf_text_bigcen_zoom(0, 120 - f * 15, msg.lines[0], f);
                gf_text_bigcen_zoom(0, 120 + f * 15, msg.lines[1], f);
            }
        }
        if (!stereo_eye || !stereo) {
            msg.zoomtime -= g_timing.g_frame_dt;
            if (msg.zoomtime < 0.0)
                msg.zoomtime = 0;
        }
    } else if (nextmsg) {
        char c;
        int i;
        msg.type = nextmsg->type;
        msg.time = nextmsg->time;
        msg.zoomtime = 0;
        msg.nlines = 0;
        i = 0;
        /* The resource text encodes a line break as two characters. */
        while ((c = *nextmsg->msg++) != 0) {
            if (c == '\\' && *nextmsg->msg == 'n') {
                ++nextmsg->msg;
                if (msg.nlines == 1) {
                    msg.lines[msg.nlines][i] = 0;
                    break;
                }
                msg.lines[msg.nlines][i] = 0;
                ++msg.nlines;
                i = 0;
            } else {
                msg.lines[msg.nlines][i] = c;
                i++;
            }
        }
        msg.lines[msg.nlines][i] = 0;
        ++msg.nlines;
        msg.mq_read_idx = (msg.mq_read_idx + 1) & 3;
    }
}

void FlushMessageQueue(void)
{
    msg.mq_read_idx = msg.mq_write_idx = 0;
    msg.time = 0;
    msg.zoomtime = 0;
}
