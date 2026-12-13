#ifndef MDK_EXECUTE_TYPES_H
#define MDK_EXECUTE_TYPES_H

typedef struct {
    unsigned long size, flags, caps, buffer_size;
    void *data;
} ExecuteBufferDesc;

#endif
