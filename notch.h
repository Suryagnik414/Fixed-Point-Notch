#ifndef NOTCH_H
#define NOTCH_H
#include <stdint.h>
/* Q2.14 coefficients in the order b0, b1, b2, a1, a2. State starts at zero. */
typedef struct {
    int16_t x1, x2, y1, y2;
} notch_state;
int16_t notch_tick(notch_state *s, const int16_t k[5], int16_t sample);
#endif
