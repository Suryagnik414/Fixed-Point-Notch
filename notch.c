#include "notch.h"

/* Direct form I. All products are widened before accumulation. */
int16_t notch_tick(notch_state *s, const int16_t k[5], int16_t sample) {
    const int64_t acc = (int64_t)k[0] * sample + (int64_t)k[1] * s->x1
                      + (int64_t)k[2] * s->x2 - (int64_t)k[3] * s->y1
                      - (int64_t)k[4] * s->y2;
    /* Signed division in C99 truncates toward zero. Round ties away from zero. */
    int64_t y = (acc + (acc >= 0 ? 8192 : -8192)) / 16384;
    if (y > INT16_MAX) y = INT16_MAX;
    if (y < INT16_MIN) y = INT16_MIN;
    s->x2 = s->x1;
    s->x1 = sample;
    s->y2 = s->y1;
    s->y1 = (int16_t)y;
    return s->y1;
}
