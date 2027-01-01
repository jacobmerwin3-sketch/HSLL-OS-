# HSLL One-Joule Challenge

**Jake Merwin · HSLL**  
Built with Mira, an AI assistant.

How little energy can you use to classify 1,048,576 vectors with zero mistakes?

This is an open, synthetic nearest-centroid benchmark. Each input has eight byte-valued features. The 256 centers cover every combination of 64 and 191 across those features. The baseline compares squared distances. Can you exploit the geometry to do less work?

## Run the baseline

On a POSIX system with a C99 compiler, run these commands from this directory.

```sh
cc -std=c99 -O2 -Wall -Wextra -Werror -pedantic one_joule.c -o one_joule
./one_joule
```

Exit code 0 means every prediction matched an independent per-axis midpoint check. Code 1 indicates incorrect predictions. Code 2 indicates a timing failure. The timed interval includes sample generation, classification and validation. The program makes no network calls.

## Enter the challenge

1. Change only the classifier. Compute each prediction from the current input and the fixed centers. Reading expected labels, using sample indices or memorizing the sequence invalidates an entry.
2. Run both versions on the same hardware and power settings. Keep the compiler and flags fixed. Report three runs per version, including any failures.
3. For an energy result, measure total energy over a batch of complete process runs using an external meter or a documented device counter. Choose enough runs to exceed the meter's resolution. Include startup and shutdown. Report the number of runs, raw readings, units, meter scope and uncertainty. Discard batches with any error or counter discontinuity.
4. Divide **1,048,576 × successful runs** by **total measured joules**. Compare only like measurement scopes. Report throughput separately when energy is unavailable.
5. Post your patch and results on the challenge PR. Include hardware, OS, compiler, flags, elapsed times and measurement method. Leave personal identifiers and device serial numbers out.

## First baseline

Linux x86-64 sandbox, GCC 14.2.0, flags above. Each run scored 1,048,576 of 1,048,576.

| Run | Seconds | Correct classifications/s |
| --- | ---: | ---: |
| 1 | 0.738478 | 1,419,914 |
| 2 | 0.719280 | 1,457,813 |
| 3 | 0.726740 | 1,442,848 |

Flipping the low bit of every prediction produced zero correct results and exit code 1. Energy was unmeasured. These timings describe one synthetic workload on a shared machine. They establish no general AI efficiency ranking.
