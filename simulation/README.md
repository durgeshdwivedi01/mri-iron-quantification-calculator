# Simulation code

All data are computer-generated. No patient data are used.

| Folder | Use |
|---|---|
| `.` | Phase 2: first simulator, candidate models, prototype |
| `v3/` | Version 3.1: held-out, stress, severe, clinical-style and examination studies |

## Repeat the version 3.1 study
Needs a C compiler, Node 20 or later, and Python with numpy, pandas and matplotlib. `SIM` is a folder for the large data files.

```
export SIM=/path/to/data
gcc -O3 -march=native -o /tmp/gen simulation/gen.c -lm
gcc -O3 -march=native -o /tmp/gen2 simulation/v3/gen2.c -lm
node simulation/v3/make.js 14 200000 $SIM/h14
node simulation/v3/eval.js $SIM/h14.jsonl $SIM/h14e.jsonl
python simulation/v3/score.py $SIM/h14e.jsonl
node simulation/v3/make2.js 5 100000 $SIM/nsevere severe
node simulation/v3/eval.js $SIM/nsevere.jsonl $SIM/nseveree.jsonl
python simulation/v3/safety.py $SIM/nseveree.jsonl
node simulation/v3/exam_sim.js 12000 $SIM/exam7.json
python simulation/v3/tables.py
```

Seeds, sizes and rules are in `v3/PROTOCOL-v3.md`.
