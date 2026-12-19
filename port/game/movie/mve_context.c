#include "core/bytes.h"
#include "mve_internal.h"
#include "mve_player.h"

MovieContext *movie_open_context(MovieRead read, void *stream, MovieOpcodeHandler handler)
{
    MovieContext saved;
    MovieContext *context;
    int failed;

    if (movie_direct_draw == 0 || movie_alloc == 0)
        return 0;
    context = movie_alloc(sizeof(*context));
    if (context == 0)
        return context;
    memset(context, 0, sizeof(*context));
    movie_save_context(&saved);
    movie_load_context(context);
    movie_io(read);
    failed = !movie_read_header(stream);
    context->handle_opcode = handler;
    if (!failed) {
        context->data = movie_next_chunk();
        context->offset = 0;
    }
    movie_save_context(context);
    movie_load_context(&saved);
    if (failed) {
        movie_close_context(context);
        return 0;
    }
    return context;
}

void movie_load_context(const MovieContext *context)
{
    movie_read = context->read;
    movie_input_buffer = context->input;
    movie_stream = context->stream;
    movie_chunk = context->chunk;
    movie_surface = context->surface;
    movie_previous_surface = context->previous_surface;
    movie_decoder_buffer = context->decoder_buffer;
    movie_pixels = context->pixels;
    movie_previous_pixels = context->previous_pixels;
    movie_blocks_wide = context->blocks_wide;
    movie_blocks_high = context->blocks_high;
    movie_field_count = context->field_count;
    movie_high_color = context->high_color;
    movie_width_bytes = context->width_bytes;
    movie_height = context->height;
    movie_last_block_offset = context->last_block_offset;
    movie_block_rows_bytes = context->block_rows_bytes;
    movie_block_skip_bytes = context->block_skip_bytes;
}

void movie_save_context(MovieContext *context)
{
    context->read = movie_read;
    context->input = movie_input_buffer;
    context->stream = movie_stream;
    context->chunk = movie_chunk;
    context->surface = movie_surface;
    context->previous_surface = movie_previous_surface;
    context->decoder_buffer = movie_decoder_buffer;
    context->pixels = movie_pixels;
    context->previous_pixels = movie_previous_pixels;
    context->blocks_wide = movie_blocks_wide;
    context->blocks_high = movie_blocks_high;
    context->field_count = movie_field_count;
    context->high_color = movie_high_color;
    context->width_bytes = movie_width_bytes;
    context->height = movie_height;
    context->last_block_offset = movie_last_block_offset;
    context->block_rows_bytes = movie_block_rows_bytes;
    context->block_skip_bytes = movie_block_skip_bytes;
}

int movie_step_context(MovieContext *context, IDirectDrawSurface **frame, unsigned *width, unsigned *height)
{
    MovieContext saved;
    byte *data;
    const byte *decodeMap;
    unsigned size;
    int result = 0;
    int oldVideoFlags;

    movie_save_context(&saved);
    movie_load_context(context);
    data = context->data;
    size = context->offset;

    for (;;) {
        unsigned map_size = 0;
        decodeMap = 0;
        if (data == 0) {
            result = -2;
            break;
        }
        for (;;) {
            unsigned used = (unsigned)(data - movie_input_buffer.bytes);
            unsigned chunk_size = movie_input_buffer.chunk_size;
            if (used > chunk_size || size + 4 > chunk_size - used) {
                result = -8;
                goto complete;
            }
            MovieOpcode op = {mdk_u16le(data + size), data[size+2], data[size+3]};
            if (op.size > chunk_size - used - size - 4) {
                result = -8;
                goto complete;
            }
            unsigned short words[7] = {0};
            unsigned highColor, field;

            data += size + sizeof(op);
            size = op.size;
            for (unsigned i = 0; i < 7 && i < size / 2; ++i)
                words[i] = mdk_u16le(data + i * 2);
            switch (op.kind) {
            case MVE_END_STREAM:
                result = -1;
                goto complete;
            case MVE_END_CHUNK:
                size = 0;
                data = movie_next_chunk();
                goto next_context_chunk;
            case MVE_INIT_VIDEO:
                highColor = op.version >= 2 ? words[3] : 0;
                oldVideoFlags = movie_video_flags;
                movie_video_flags = 0;
                if (highColor || (op.version >= 1 && words[2] != 1) ||
                    !movie_configure_video(words[0], words[1], op.version >= 1 ? words[2] : 1, highColor)) {
                    result = -5;
                    movie_video_flags = oldVideoFlags;
                    goto complete;
                }
                movie_video_flags = oldVideoFlags;
                break;
            case MVE_SHOW_FRAME:
                field = 0;
                if (op.version >= 1)
                    field = words[2];
                if (field != 0) {
                    result = -8;
                } else {
                    *frame = movie_surface;
                    *width = movie_width_bytes;
                    *height = movie_height;
                }
                goto complete;
            case MVE_DECODE_MAP:
                decodeMap = data;
                map_size = size;
                break;
            case MVE_VIDEO_PACKED:
                if (op.version < 3 || size < 14 || map_size * 2 < (unsigned)words[4] * words[5]) {
                    result = -8;
                    goto complete;
                }
                if (words[6] & 1)
                    movie_swap_surfaces();
                if (movie_high_color) {
                    result = -8;
                    goto complete;
                }
                movie_decode_tables();
                if (!movie_lock_surfaces()) {
                    result = -12;
                    goto complete;
                }
                int ok = movie_decode_packed(decodeMap, data + 14, words[2], words[3],
                                             words[4], words[5], size - 14);
                movie_unlock_surfaces();
                if (!ok) {
                    result = -8;
                    goto complete;
                }
                break;
            default:
                if (context->handle_opcode != 0) {
                    result = context->handle_opcode(op.kind, op.version, data);
                    if (result != 0)
                        goto complete;
                }
                break;
            }
        }
next_context_chunk:;
    }

complete:
    movie_save_context(context);
    context->data = data;
    context->offset = size;
    movie_load_context(&saved);
    movie_decode_tables();
    return result;
}

void movie_close_context(MovieContext *context)
{
    MovieContext saved;

    movie_save_context(&saved);
    movie_load_context(context);
    movie_end_input();
    movie_release_surfaces();
    movie_load_context(&saved);
    if (movie_free != 0)
        movie_free(context);
}
