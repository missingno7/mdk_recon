#include "mve_internal.h"
#include "mve_player.h"

extern int movie_current_mode;
extern MovieControl movie_control;

/* The frame-grab path uses the same movie result codes as the playback path. */
enum MovieResult {
    MOVIE_END = -1,
    MOVIE_IO = -2,
    MOVIE_TIMER = -3,
    MOVIE_AUDIO = -4,
    MOVIE_VIDEO = -5,
    MOVIE_RESOLUTION = -6,
    MOVIE_MODE = -7,
    MOVIE_FORMAT = -8,
    MOVIE_COLOR = -9,
    MOVIE_UNPREPARED = -10,
    MOVIE_DIRECTDRAW = -11
};
#define MOVIE_SURFACE_LOST (-12)

/* The graphics mode setter is empty. Game playback clears the initialized flag before stepping frames. */
int __cdecl movie_set_graphics_mode(short mode)
{
    return 0;
}

void __cdecl movie_use_default_mode(void)
{
    movie_mode_initialized = 1;
    movie_current_mode = 0;
}

void __cdecl movie_video(IDirectDraw *draw)
{
    movie_direct_draw = draw;
}

void __cdecl movie_set_control(MovieControl control)
{
    movie_control = control;
}

void __cdecl movie_set_video_flags(int flags)
{
    movie_video_flags = flags;
}

void __cdecl movie_set_horizontal_divisor(unsigned divisor)
{
    if (divisor == 3)
        movie_display_mode = 3;
    else
        movie_display_mode = 4;
}

void __cdecl movie_frame_counts(unsigned *frames, unsigned *dropped)
{
    *frames = movie_frames_shown;
    *dropped = movie_frames_dropped;
}

/* Prepare the stream and its buffers before calling the frame step entry. */
int __cdecl rmprepmovie(void *stream, int x, int y, unsigned track)
{
    movie_make_decoder_writable();
    if (movie_direct_draw == 0)
        return MOVIE_DIRECTDRAW;

    movie_dst_x = x;
    movie_dst_y = y;
    /* The original track mask requires a shift count below 32. */
    movie_track_mask = 1U << track;
    if (movie_track_mask == 0)
        movie_track_mask = 1;
    if (!movie_read_header(stream)) {
        movie_finish_playback();
        return MOVIE_FORMAT;
    }
    movie_chunk_data = movie_next_chunk();
    movie_chunk_offset = 0;
    if (movie_chunk_data == 0) {
        movie_finish_playback();
        return MOVIE_IO;
    }
    movie_prepared = 1;
    movie_held = 0;
    movie_frames_shown = 0;
    movie_frames_dropped = 0;
    return 0;
}

int __cdecl movie_read_header(void *stream)
{
    const MovieFileHeader *header;

    movie_stream = stream;
    header = (const MovieFileHeader *)movie_read_bytes(sizeof(*header));
    /* The header contains a 20-byte signature, marker, version and a word checked against the
     * complemented version. */
    if (header != 0 && memcmp(header->magic, "Interplay MVE File\x1a", 20) == 0 &&
        ~header->version - header->check == -0x1234 &&
        header->version == 0x100 && header->marker == 0x1a) {
        movie_chunk = header->firstChunk;
        return 1;
    }
    return 0;
}

byte *__cdecl movie_read_bytes(unsigned size)
{
    byte *bytes = movie_reserve_buffer(&movie_input_buffer, size);

    if (bytes == 0)
        return 0;
    return movie_read(movie_stream, bytes, size) ? bytes : 0;
}

byte *__cdecl movie_reserve_buffer(MovieBuffer *buffer, unsigned size)
{
    byte *bytes;

    if (buffer->capacity >= size)
        return buffer->bytes;
    if (movie_alloc != 0) {
        movie_free_buffer(buffer);
        size += 100; /* Keep 100 bytes of spare capacity when growing the buffer. */
        bytes = movie_alloc(size);
        if (bytes == 0)
            return 0;
        movie_set_buffer(buffer, size, bytes);
        buffer->owned = 1;
        return buffer->bytes;
    }
    return 0;
}

byte *__cdecl movie_next_chunk(void)
{
    byte *bytes = movie_read_bytes(movie_chunk.size + sizeof(MovieChunkHeader));

    if (bytes == 0)
        return 0;
    movie_chunk = *(const MovieChunkHeader *)(bytes + movie_chunk.size);
    return bytes;
}

void __cdecl movie_make_decoder_writable(void)
{
    DWORD protection;
    byte *start = (byte *)movie_decode_dpcm_mono;

    if (!movie_decoder_unprotected) {
        /* The decoder patches instructions in place. The writable span depends on the order of the
         * linked library code. */
        if (!VirtualProtect(start, set_file_pointer_thunk - start,
                PAGE_EXECUTE_READWRITE, &protection))
            GetLastError();
        movie_decoder_unprotected = 1;
    }
}

int __cdecl movie_hold(void)
{
    if (!movie_held) {
        movie_stop_audio();
        movie_held = 1;
    }
    movie_timer_tick();
    return 0;
}

int __cdecl movie_timer_tick(void)
{
    /* Unsigned WinMM arithmetic makes this wait a single poll. */
    int waited = 0;

    if (!movie_timer_started)
        return 0;
    /* The original uses unsigned addition here and never takes the negative-time wait. Preserve the
     * difference from movie_wait_for_clock. */
    while (timeGetTime() + movie_clock_deadline < 0)
        waited = 1;
    movie_clock_deadline += movie_clock_period;
    return waited;
}

void __cdecl movie_stop_audio(void)
{
    if (movie_sound_buffer != 0)
        IDirectSoundBuffer_Stop(movie_sound_buffer);
}

int __cdecl rmstepmovie(void)
{
    unsigned size = movie_chunk_offset;
    const byte *data = movie_chunk_data;
    const byte *skipMap, *decodeMap;
    int result;

    if (!movie_prepared)
        return MOVIE_UNPREPARED;
    if (movie_held) {
        movie_resume_noop();
        movie_held = 0;
    }

    for (;;) {
        skipMap = 0;
        decodeMap = 0;
        if (data == 0) {
            result = MOVIE_IO;
            break;
        }
        for (;;) {
            MovieOpcode op = *(const MovieOpcode *)(data + size);
            const unsigned short *words;
            unsigned field, width;
            short mode;

            data += size + sizeof(op);
            size = op.size;
            words = (const unsigned short *)data;
            switch (op.kind) {
            case MVE_END_STREAM:
                result = MOVIE_END;
                goto done;
            case MVE_END_CHUNK:
                size = 0;
                data = movie_next_chunk();
                goto next_chunk;
            case MVE_CREATE_TIMER:
                if (!movie_configure_timer(*(const unsigned *)data, words[2])) {
                    result = MOVIE_TIMER;
                    goto playback_error;
                }
                break;
            case MVE_INIT_AUDIO:
                if (!movie_configure_audio(words[0],
                        op.version ? *(const unsigned *)(data + 6) :
                            *(const unsigned *)(data + 6) & 0xffff,
                        words[1] & 1, words[2], (words[1] & 2) >> 1,
                        op.version >= 1 ? (words[1] & 4) >> 2 : 0)) {
                    result = MOVIE_AUDIO;
                    goto playback_error;
                }
                break;
            case MVE_START_AUDIO:
                movie_sync_audio();
                break;
            case MVE_INIT_VIDEO:
                /* Audio setup reads flags, rate and a size at byte six. The packed video rectangle is in
                 * words 2 through 5, followed by flags and the stream at byte 14. */
                if (!movie_configure_video(words[0], words[1], op.version >= 1 ? words[2] : 1,
                        op.version >= 2 ? words[3] : 0)) {
                    result = MOVIE_VIDEO;
                    goto playback_error;
                }
                width = (movie_width_bytes * 4 / movie_display_mode) & ~15U;
                if (movie_high_color)
                    width >>= 1;
                if ((movie_dst_x > 0 ? movie_dst_x : 0) + width > movie_screen_width ||
                    (movie_dst_y > 0 ? movie_dst_y : 0) + movie_height > movie_screen_height) {
                    result = MOVIE_RESOLUTION;
                    goto playback_error;
                }
                if (movie_high_color && movie_bank_switch == 0) {
                    result = MOVIE_RESOLUTION;
                    goto playback_error;
                }
                break;
            case MVE_VIDEO_UNMAPPED:
                if (words[6] & 1)
                    movie_swap_surfaces();
                if (!movie_lock_surfaces()) {
                    result = MOVIE_SURFACE_LOST;
                    goto playback_error;
                }
                movie_decode_unmapped(data + 14, words[2], words[3], words[4], words[5]);
                movie_unlock_surfaces();
                break;
            case MVE_SHOW_FRAME:
                ++movie_frames_shown;
                field = 0;
                if (op.version >= 1)
                    field = words[2];
                if (words[1] && skipMap == 0 && movie_bank_switch == 0)
                    movie_apply_gradient(words[0], words[1]);
                else
                    movie_apply_palette(words[0], words[1]);
                if (skipMap != 0) {
                    movie_present_noop(movie_dst_x, movie_dst_y, skipMap);
                } else if (movie_drop_frame && !words[1]) {
                    movie_previous_frame_dropped = 1;
                    ++movie_frames_dropped;
                } else {
                    movie_present(movie_dst_x, movie_dst_y, field);
                }
                if (words[1] && skipMap == 0 && movie_bank_switch == 0)
                    movie_apply_palette(words[0], words[1]);
                movie_chunk_data = (byte *)data;
                movie_chunk_offset = size;
                return 0;
            case MVE_SOUND_DATA:
            case MVE_SOUND_SILENCE:
                if (movie_track_mask & words[1])
                    movie_queue_audio(op.kind == MVE_SOUND_DATA ? data + 6 : 0, words[2]);
                break;
            case MVE_CHANGE_MODE:
                if (movie_mode_initialized) {
                    mode = words[2];
                    if (movie_video_flags && !(movie_video_flags & 4))
                        mode |= 0x8000;
                    if (movie_current_mode != mode && !movie_set_graphics_mode(mode)) {
                        result = MOVIE_MODE;
                        goto playback_error;
                    }
                    movie_mode_initialized = 1;
                    movie_current_mode = mode;
                }
                break;
            case MVE_GRADIENT:
                movie_build_gradient(data[0], data[1], data[2], data[3], data[4], data[5]);
                break;
            case MVE_PALETTE:
                movie_load_palette(data + 4, words[0], words[1]);
                break;
            case MVE_PACKED_PALETTE:
                movie_decode_palette(data);
                break;
            case MVE_SKIP_MAP:
                skipMap = data;
                break;
            case MVE_DECODE_MAP:
                decodeMap = data;
                break;
            case MVE_VIDEO_WITH_SKIP_MAP:
                if (words[6] & 1)
                    movie_swap_surfaces();
                if (!movie_lock_surfaces()) {
                    result = MOVIE_SURFACE_LOST;
                    goto playback_error;
                }
                movie_decode_with_skip_map(skipMap, decodeMap, data + 14, words[2], words[3], words[4], words[5]);
                movie_unlock_surfaces();
                break;
            case MVE_VIDEO_PACKED:
                if (op.version < 3) {
                    result = MOVIE_FORMAT;
                    goto playback_error;
                }
                if (words[6] & 1)
                    movie_swap_surfaces();
                if (movie_high_color) {
                    if (movie_video_flags) {
                        result = MOVIE_FORMAT;
                        goto playback_error;
                    }
                    if (!movie_lock_surfaces()) {
                        result = MOVIE_SURFACE_LOST;
                        goto playback_error;
                    }
                    movie_decode_packed_hicolor(decodeMap, data + 14, words[2], words[3], words[4], words[5]);
                    movie_unlock_surfaces();
                /* The original scaled decoder has two separate cases that call the same entry. */
                } else if ((movie_video_flags & 3) == 1) {
                    if (!movie_lock_surfaces()) {
                        result = MOVIE_SURFACE_LOST;
                        goto playback_error;
                    }
                    movie_decode_packed_scaled(decodeMap, data + 14, words[2], words[3], words[4], words[5]);
                    movie_unlock_surfaces();
                } else if ((movie_video_flags & 3) == 2) {
                    if (!movie_lock_surfaces()) {
                        result = MOVIE_SURFACE_LOST;
                        goto playback_error;
                    }
                    movie_decode_packed_scaled(decodeMap, data + 14, words[2], words[3], words[4], words[5]);
                    movie_unlock_surfaces();
                } else {
                    if (!movie_lock_surfaces()) {
                        result = MOVIE_SURFACE_LOST;
                        goto playback_error;
                    }
                    movie_decode_packed(decodeMap, data + 14, words[2], words[3], words[4], words[5]);
                    movie_unlock_surfaces();
                }
                break;
            }
        }
next_chunk:;
    }

playback_error:
    movie_finish_playback();
done:
    return result;
}

int __cdecl movie_configure_timer(unsigned rate, unsigned subdivision)
{
    /* The period is stored negated. Adding the deadline word to the clock gives a negative signed offset
     * before the frame is due. */
    unsigned period = -((subdivision * rate + 500) / 1000);
    if (movie_timer_started && period == movie_clock_period)
        return 1;
    movie_timer_tick();
    movie_clock_period = period;
    movie_start_timer(period);
    return 1;
}

void __cdecl movie_start_timer(unsigned period)
{
    unsigned deadline = period - timeGetTime();

    movie_timer_started = 1;
    movie_clock_deadline = deadline;
}

int __cdecl movie_configure_audio(unsigned lead, unsigned bufferBytes, unsigned stereo,
    unsigned rate, unsigned sixteenBit, unsigned compressed)
{
    MovieWaveFormat format;
    MovieSoundDesc desc;

    if (movie_direct_sound == 0)
        return 1;
    movie_sample_clock();
    movie_release_audio();
    movie_audio_stereo = stereo;
    movie_audio_16bit = sixteenBit;
    movie_audio_compressed = compressed;

    desc.size = sizeof(desc);
    desc.flags = DSDESC_PLAYBACK_FLAGS;
    /* The playback buffer is one and a half times the requested size rounded down to four bytes. A
     * separate ring retains 60 write positions. */
    desc.bufferBytes = (bufferBytes + (bufferBytes >> 1)) & ~3U;
    desc.reserved = 0;
    format.formatTag = 1;
    desc.format = &format;
    format.channels = stereo ? 2 : 1;
    format.samplesPerSecond = rate;
    format.blockAlign = (stereo ? 2 : 1) * (sixteenBit ? 2 : 1);
    format.bytesPerSecond = rate * format.blockAlign;
    format.bitsPerSample = sixteenBit ? 16 : 8;
    format.extraSize = 0;
    movie_audio_write_index = 0;
    movie_audio_read_index = 0;
    if (movie_direct_sound->lpVtbl->CreateSoundBuffer(movie_direct_sound, &desc, &movie_sound_buffer, 0) != 0)
        return 0;
    movie_audio_write_pos = 0;
    movie_audio_caps.size = sizeof(movie_audio_caps);
    return movie_sound_buffer->lpVtbl->GetCaps(movie_sound_buffer, &movie_audio_caps) == 0;
}

void __cdecl movie_sample_clock(void)
{
    if (movie_timer_started)
        while (timeGetTime() + movie_clock_deadline < 0)
            ;
}

void __cdecl movie_release_audio(void)
{
    if (movie_sound_buffer != 0) {
        IDirectSoundBuffer_Stop(movie_sound_buffer);
        IDirectSoundBuffer_Release(movie_sound_buffer);
        movie_sound_buffer = 0;
    }
}

#define RING_CONTAINS(first, end, pos) \
    ((first) > (end) ? (first) <= (pos) || (end) > (pos) : (first) <= (pos) && (end) > (pos))

void __cdecl movie_sync_audio(void)
{
    DWORD target, play, write, status;
    HRESULT result;
    int waited;
    /* The timer stores a negative period. Use signed shifts for the frame offsets. */
    const int *period = (const int *)&movie_clock_period;

    movie_drop_frame = movie_wait_for_clock(*period >> 2) > (-*period >> 1) &&
        !movie_previous_frame_dropped;
    movie_previous_frame_dropped = 0;
    if (movie_direct_sound == 0 || movie_sound_buffer == 0)
        return;
    waited = 0;
    for (;;) {
        result = movie_sound_buffer->lpVtbl->GetStatus(movie_sound_buffer, &status);
        if (result != 0)
            return;
        if (movie_sound_buffer->lpVtbl->GetCurrentPosition(movie_sound_buffer, &play, &write) != 0)
            return;
        write = movie_audio_write_pos;
        target = (movie_audio_positions[movie_audio_read_index] - movie_audio_packet_bytes +
            movie_audio_caps.bufferBytes) % movie_audio_caps.bufferBytes;
        if (!RING_CONTAINS(play, write, target) || !(status & DSBSTATUS_PLAYING))
            break;
        waited = 1;
    }
    if (waited)
        movie_start_timer(movie_clock_period + (*period >> 2));

    if (!(status & DSBSTATUS_PLAYING)) {
        target = (movie_audio_positions[movie_audio_read_index] + movie_audio_caps.bufferBytes) %
            movie_audio_caps.bufferBytes;
        if (RING_CONTAINS(play, write, target)) {
            if (movie_sound_buffer->lpVtbl->SetCurrentPosition(movie_sound_buffer, target) != 0 ||
                movie_sound_buffer->lpVtbl->Play(movie_sound_buffer, 0, 0, DSBPLAY_LOOPING) != 0)
                return;
            movie_start_timer(movie_clock_period);
        }
    } else {
        long margin;

        target = (movie_audio_positions[movie_audio_read_index] + movie_audio_caps.bufferBytes +
            movie_audio_packet_bytes) % movie_audio_caps.bufferBytes;
        margin = write - play;
        if (margin < 0)
            margin += movie_audio_caps.bufferBytes;
        margin = movie_audio_caps.bufferBytes - margin - 1;
        if (margin > (long)movie_audio_caps.bufferBytes / 2)
            margin = movie_audio_caps.bufferBytes >> 1;
        play = (play - margin + movie_audio_caps.bufferBytes) % movie_audio_caps.bufferBytes;
        if (!RING_CONTAINS(play, write, target))
            IDirectSoundBuffer_Stop(movie_sound_buffer);
    }
    if (movie_audio_read_index != movie_audio_write_index) {
        if (movie_audio_read_index == MOVIE_AUDIO_QUEUE_LENGTH - 1)
            movie_audio_read_index = 0;
        else
            ++movie_audio_read_index;
    }
}

int __cdecl movie_wait_for_clock(unsigned adjustment)
{
    unsigned *deadline = &movie_clock_deadline;
    int lateness;

    if (!movie_timer_started)
        return 0;
    adjustment += *deadline;
    do {
        lateness = (int)(timeGetTime() + adjustment);
    } while (lateness < 0);
    *deadline += movie_clock_period;
    return lateness;
}

void __cdecl movie_queue_audio(const byte *data, DWORD size)
{
    void *first, *second;
    DWORD firstBytes, secondBytes, play, write;
    unsigned predictor = 0;
    int initial = 1;

    movie_audio_packet_bytes = size;
    if (movie_sound_buffer == 0 || movie_audio_write_index + 1 ==
            (movie_audio_read_index ? movie_audio_read_index : MOVIE_AUDIO_QUEUE_LENGTH))
        return;
    if (movie_sound_buffer->lpVtbl->GetCurrentPosition(movie_sound_buffer, &play, &write) != 0)
        return;
    write = movie_audio_write_pos;
    if (movie_sound_buffer->lpVtbl->Lock(movie_sound_buffer, write, size,
            &first, &firstBytes, &second, &secondBytes, 0) != 0)
        return;
    if (firstBytes) {
        predictor = movie_write_audio(first, &data, firstBytes, 0, 1);
        initial = 0;
        movie_audio_write_pos += firstBytes;
    }
    if (secondBytes) {
        movie_write_audio(second, &data, secondBytes, predictor, initial);
        movie_audio_write_pos = secondBytes;
    }
    if (movie_audio_write_pos == movie_audio_caps.bufferBytes)
        movie_audio_write_pos = 0;
    movie_sound_buffer->lpVtbl->Unlock(movie_sound_buffer, first, firstBytes, second, secondBytes);
    movie_audio_positions[movie_audio_write_index] = write;
    if (movie_audio_write_index == MOVIE_AUDIO_QUEUE_LENGTH - 1)
        movie_audio_write_index = 0;
    else
        ++movie_audio_write_index;
}

unsigned __cdecl movie_write_audio(byte *output, const byte **source, unsigned size,
    unsigned predictor, int first)
{
    const byte *input = *source;

    if (input == 0) {
        memset(output, movie_audio_16bit ? 0 : 128, size);
    } else if (movie_audio_compressed) {
        if (!movie_audio_stereo) {
            if (first) {
                predictor = *(const unsigned short *)input;
                *(unsigned short *)output = (unsigned short)predictor;
                input += 2;
                output += 2;
                size -= 2;
            }
            predictor = movie_decode_dpcm_mono(output, input, size >> 1, predictor);
            input += size >> 1;
        } else {
            if (first) {
                predictor = *(const unsigned *)input;
                *(unsigned *)output = predictor;
                input += 4;
                output += 4;
                size -= 4;
            }
            predictor = movie_decode_dpcm_stereo(output, input, size >> 2, predictor);
            input += size >> 1;
        }
    } else {
        memcpy(output, input, size);
        input += size;
    }
    *source = input;
    return predictor;
}

void __cdecl movie_resume_noop(void)
{
}

enum MovieSurfaceFormat {
    /* The movie surfaces use offscreen plain system memory and either indexed RGB or 5-5-5 RGB. */
    MOVIE_DESC = 0x1007,
    MOVIE_CAPS = 0x840,
    MOVIE_RGB = 0x40,
    MOVIE_INDEXED = 0x60,
    MOVIE_RED = 0x7c00,
    MOVIE_GREEN = 0x03e0,
    MOVIE_BLUE = 0x001f
};

int __cdecl movie_configure_video(unsigned blocksWide, unsigned blocksHigh, unsigned fields, int highColor)
{
    DDSURFACEDESC desc;

    if (movie_surface != 0) {
        IDirectDrawSurface_Release(movie_surface);
        movie_surface = 0;
    }
    if (movie_previous_surface != 0) {
        IDirectDrawSurface_Release(movie_previous_surface);
        movie_previous_surface = 0;
    }
    movie_blocks_wide = (byte)blocksWide;
    movie_blocks_high = (byte)blocksHigh;
    movie_field_count = (byte)fields;
    movie_width_bytes = blocksWide * 8;
    movie_height = fields * blocksHigh * 8;
    if (movie_video_flags)
        movie_height >>= 1;
    memset(&desc, 0, sizeof(desc));
    desc.width = movie_width_bytes;
    desc.height = movie_height;
    desc.dwSize = sizeof(desc);
    desc.flags = MOVIE_DESC;
    desc.caps = MOVIE_CAPS;
    desc.format.size = sizeof(desc.format);
    if (highColor) {
        desc.format.flags = MOVIE_RGB;
        desc.format.bitCount = 16;
        desc.format.redMask = MOVIE_RED;
        desc.format.greenMask = MOVIE_GREEN;
        desc.format.blueMask = MOVIE_BLUE;
    } else {
        desc.format.flags = MOVIE_INDEXED;
        desc.format.bitCount = 8;
    }
    if (movie_direct_draw->lpVtbl->CreateSurface(movie_direct_draw, &desc, &movie_surface, 0) != DD_OK)
        return 0;
    if (movie_direct_draw->lpVtbl->CreateSurface(movie_direct_draw, &desc, &movie_previous_surface, 0) != DD_OK)
        return 0;

    movie_high_color = highColor;
    movie_last_block_offset = movie_width_bytes * fields - 8;
    if (highColor) {
        movie_width_bytes <<= 1;
        movie_last_block_offset <<= 1;
    }
    movie_block_rows_bytes = movie_width_bytes * fields * 8;
    movie_block_skip_bytes = movie_block_rows_bytes - movie_width_bytes * fields;
    movie_decode_tables();
    return 1;
}

int __cdecl movie_lock_surfaces(void)
{
    DDSURFACEDESC desc;

    desc.dwSize = sizeof(desc);
    if (movie_surface == 0 || movie_previous_surface == 0)
        return 0;
    if (IDirectDrawSurface_Lock(movie_surface, 0, &desc, 0, 0) != DD_OK)
        return 0;
    movie_pixels = desc.lpSurface;
    if (IDirectDrawSurface_Lock(movie_previous_surface, 0, &desc, 0, 0) != DD_OK) {
        IDirectDrawSurface_Unlock(movie_surface, 0);
        return 0;
    }
    movie_previous_pixels = desc.lpSurface;
    return 1;
}

void __cdecl movie_unlock_surfaces(void)
{
    IDirectDrawSurface_Unlock(movie_surface, 0);
    IDirectDrawSurface_Unlock(movie_previous_surface, 0);
}

void __cdecl movie_swap_surfaces(void)
{
    IDirectDrawSurface *old = movie_previous_surface;

    movie_previous_surface = movie_surface;
    movie_surface = old;
}

void __cdecl movie_present(int x, int y, unsigned field)
{
    unsigned pitch = movie_width_bytes;
    unsigned width = ((pitch * 4 / movie_display_mode - 12) & ~15U) + 12;

    movie_display_59a8c0 = pitch - (width >> 2) * movie_display_mode;
    if (x < 0)
        x = movie_high_color ? (movie_screen_width - (width >> 1)) >> 1 :
            (movie_screen_width - width) >> 1;
    if (movie_high_color)
        x *= 2;
    if (y < 0)
        y = (movie_video_flags & 4) ? (movie_screen_height - movie_height * 2) >> 1 :
            (movie_screen_height - movie_height) >> 1;
    x &= ~3;
    if (movie_video_flags & 4)
        y >>= 1;
    if (field != 0) {
        movie_present_mapped(movie_pixels, pitch, movie_height, movie_change_x_bytes,
            movie_change_y, movie_change_width_bytes, movie_change_rows, x, y, field);
    } else if (movie_display_mode != 4) {
        movie_show_callback(movie_surface, pitch, movie_height, 0, movie_change_y,
            width, movie_change_rows, x, y);
    } else {
        movie_show_callback(movie_surface, pitch, movie_height, movie_change_x_bytes,
            movie_change_y, movie_change_width_bytes, movie_change_rows, x, y);
    }
}

void __cdecl movie_present_noop(int x, int y, const byte *skipMap)
{
}

void __cdecl movie_apply_palette(unsigned first, unsigned count)
{
    if (!movie_high_color)
        movie_palette_callback(&movie_palette_data[0][0], first, count);
}

void __cdecl movie_apply_gradient(unsigned first, unsigned count)
{
    if (!movie_high_color)
        movie_palette_callback(&movie_gradient_palette[0][0], first, count);
}

void __cdecl movie_build_gradient(int baseRed, int rowsRed, int colsRed,
    int baseGreen, int rowsGreen, int colsGreen)
{
    int row, col;

    for (row = 0; row < rowsRed; ++row) {
        for (col = 0; col < colsRed; ++col) {
            int index = baseRed + row * colsRed + col;

            /* The gradient assumes at least two rows and two columns for endpoint interpolation. */
            movie_palette_data[index][0] = (byte)(row * 63 / (rowsRed - 1));
            movie_palette_data[index][1] = 0;
            movie_palette_data[index][2] = (byte)((col * 63 / (colsRed - 1)) * 5 / 8);
        }
    }
    for (row = 0; row < rowsGreen; ++row) {
        for (col = 0; col < colsGreen; ++col) {
            int index = baseGreen + row * colsGreen + col;

            movie_palette_data[index][0] = 0;
            movie_palette_data[index][1] = (byte)(row * 63 / (rowsGreen - 1));
            movie_palette_data[index][2] = (byte)((col * 63 / (colsGreen - 1)) * 5 / 8);
        }
    }
}

void __cdecl movie_load_palette(const byte *colors, unsigned first, unsigned count)
{
    memcpy(movie_palette_data[first], colors, count * sizeof(movie_palette_data[0]));
}

void __cdecl movie_finish_playback(void)
{
    if (movie_prepared) {
        movie_timer_tick();
        movie_end_timer();
        movie_release_audio();
        movie_prepared = 0;
    }
}

void __cdecl movie_end_timer(void)
{
    movie_timer_started = 0;
}

int __cdecl movie_play(void *stream, int x, int y, unsigned track)
{
    int result = rmprepmovie(stream, x, y, track);

    while (result == 0) {
        result = rmstepmovie();
        if (result != 0)
            break;
        do {
            result = movie_control();
            if (result != MOVIE_END)
                break;
            result = movie_hold();
        } while (result == 0);
    }
    movie_finish_playback();
    return result == MOVIE_END ? 0 : result;
}

int __cdecl movie_play_without_cleanup(void *stream, int x, int y, unsigned track)
{
    int result = rmprepmovie(stream, x, y, track);

    while (result == 0) {
        result = rmstepmovie();
        if (result != 0)
            break;
        do {
            result = movie_control();
            if (result != MOVIE_END)
                break;
            result = movie_hold();
        } while (result == 0);
    }
    return result == MOVIE_END ? 0 : result;
}

void __cdecl rmendmovie(void)
{
    movie_finish_playback();
    movie_end_input();
    movie_end_audio();
    movie_release_surfaces();
}

void __cdecl movie_end_input(void)
{
    movie_free_buffer(&movie_input_buffer);
}

void __cdecl movie_end_audio(void)
{
}

void __cdecl movie_release_surfaces(void)
{
    if (movie_surface != 0)
        IDirectDrawSurface_Release(movie_surface);
    movie_surface = 0;
    if (movie_previous_surface != 0)
        IDirectDrawSurface_Release(movie_previous_surface);
    movie_previous_surface = 0;
}

const char *__cdecl movie_error_string(int code)
{
    /* Result codes are clamped to -13 through 2 and indexed from the success end of the message table. */
    const char *messages[16];

    messages[0] = "Movie aborted with special code";
    messages[1] = "Movie aborted";
    messages[3] = messages[2] = "Movie completed normally";
    messages[4] = "File I/O error or Unable to allocate I/O buffers";
    messages[5] = "Unable to create timer";
    messages[6] = "Unable to allocate sound buffers";
    messages[7] = "Unable to allocate video buffers";
    messages[8] = "Insufficient screen resolution for movie";
    messages[9] = "Unable to setup graphics mode used by movie";
    messages[10] = "Invalid movie file";
    messages[11] = "Incorrect screen color mode";
    messages[12] = "StepMovie() without PrepMovie()";
    messages[13] = "Unable to initialize DirectDraw";
    messages[14] = "DirectDraw Surface Lost";
    messages[15] = "Unknown movie error code";
    if (code >= 2)
        code = 2;
    if (code <= -13)
        code = -13;
    return messages[2 - code];
}
