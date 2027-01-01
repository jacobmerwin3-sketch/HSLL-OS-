/* HSLL One-Joule Challenge v1 | Jake Merwin and Mira (AI assistant)
 * cc -std=c99 -O2 one_joule.c -o one_joule && ./one_joule
 * Synthetic classifier workload. No device identifiers or network access.
 */
#define _POSIX_C_SOURCE 200809L
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <stdlib.h>

enum { DIM = 8, CLASSES = 256, COUNT = 65536, ROUNDS = 16 };
static uint8_t samples[COUNT][DIM], labels[COUNT], observed[COUNT];
static uint8_t centers[CLASSES][DIM];

/* Candidate region. Replace only this function for a comparable entry. */
static unsigned classify(const uint8_t *x) {
    unsigned best = 0, distance = UINT32_MAX;
    for (unsigned c = 0; c < CLASSES; ++c) {
        unsigned d = 0;
        for (unsigned j = 0; j < DIM; ++j) {
            int delta = (int)x[j] - centers[c][j];
            d += (unsigned)(delta * delta);
        }
        if (d < distance) { distance = d; best = c; }
    }
    return best;
}
/* End candidate region. */

static double seconds(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) { perror("clock"); exit(2); }
    return (double)t.tv_sec + (double)t.tv_nsec / 1e9;
}

int main(void) {
    uint32_t state = 20270101u;
    for (unsigned c = 0; c < CLASSES; ++c)
        for (unsigned j = 0; j < DIM; ++j)
            centers[c][j] = (c & (1u << j)) ? 191 : 64;

    puts("HSLL One-Joule Challenge v1 | Jake Merwin x Mira");
    double start = seconds();
    unsigned correct = 0;
    for (unsigned r = 0; r < ROUNDS; ++r) {
        for (unsigned i = 0; i < COUNT; ++i) {
            unsigned label = 0;
            for (unsigned j = 0; j < DIM; ++j) {
                state = state * 1664525u + 1013904223u;
                unsigned x = state >> 24;
                samples[i][j] = (uint8_t)x;
                /* Independent oracle. Midpoint of 64 and 191 is 127.5. */
                label |= (x >= 128u) << j;
            }
            labels[i] = (uint8_t)label;
        }
        for (unsigned i = 0; i < COUNT; ++i) {
            unsigned prediction = classify(samples[i]);
            if (prediction >= CLASSES) { fputs("Invalid class\n", stderr); return 1; }
            observed[i] = (uint8_t)prediction;
        }
        for (unsigned i = 0; i < COUNT; ++i) correct += observed[i] == labels[i];
    }
    double elapsed = seconds() - start;
    if (elapsed <= 0) return 2;
    printf("correct=%u total=%u seconds=%.6f verified_per_second=%.0f\n",
           correct, (unsigned)(ROUNDS * COUNT), elapsed, correct / elapsed);
    puts("joules=unmeasured verified_per_joule=unmeasured");
    return correct == ROUNDS * COUNT ? 0 : 1;
}
