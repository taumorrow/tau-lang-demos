# Tau Language Demos

Runnable demos and tutorials for the [Tau Language](https://github.com/IDNI/tau-lang) —
a language whose specifications are first-class values of a decidable algebra.

The centerpiece is the **Tau-Nomic Tutorial Series**: a living, self-amending
constitution, explained in twelve self-contained `.tau` files. Every claim in
the series is a runnable query, and every file declares its expected outputs
as a machine-readable contract — so the series **checks itself** against your
binary.

## The Tau-Nomic Tutorial Series

| Part | File | What it shows |
|------|------|---------------|
| 00 | `nomic_00_read_me_first.tau` | Orientation: what tau-nomic is, how to read the series |
| 01 | `nomic_01_specs_as_values.tau` | Specifications as decidable values: meet, entailment, self-reference without paradox |
| 02 | `nomic_02_decide_not_vote.tau` | Idempotence: why a deciding kernel has no use for majorities |
| 03 | `nomic_03_living_constitution.tau` | The kernel starts to run: law as temporal state, adopt/reject as arithmetic |
| 04 | `nomic_04_actions.tau` | Judging deeds under the law: legal / irregular / unconstitutional |
| 05 | `nomic_05_ratchet.tau` | Irreversibility and path-dependence |
| 06 | `nomic_06_eternity_clause.tau` | A real constitution's core (German Basic Law, Art. 79(3)) mechanized |
| 07 | `nomic_07_the_map.tau` | What reduces to SAT, what is irreplaceable, which query form scales |
| 08 | `nomic_08_the_edges.tau` | What honestly stays outside: translation, enforcement, identity, choice |
| 09 | `nomic_09_the_full_palette.tau` | Appendix: scoped, quantitative and temporal rights; a guarantee over all future amendments |
| 10 | `nomic_10_the_trilemma.tau` | Appendix II: who amends the amendment rule? |
| 10b | `nomic_10b_the_fortress_at_founding.tau` | Appendix II, second half: the same guard, born instead of adopted - and why that changes everything |
| 11 | `nomic_11_typed_world.tau` | Appendix III: a typed world - ADTs, structured moves, the ratchet over tuple streams (needs a 2026-08-28+ build) |

Read them in order — each part builds on the last. Three parts replay entire
constitutional histories by themselves when you run the file.

### Running the series

You need a `tau` binary (build it from [IDNI/tau-lang](https://github.com/IDNI/tau-lang);
the series was developed against 0.7.0-alpha builds). Then:

```bash
# the whole series, checked against the contracts in each file header:
TAU_BIN=/path/to/tau ./nomic_run_all.sh

# a single part:
/path/to/tau -q < nomic_01_specs_as_values.tau
```

`nomic_run_all.sh` runs every file and compares the actual outputs against the
`EXPECTED-RESULTS` / `EXPECTED-CODES` / `EXPECTED-TF` headers. On a matching
binary it ends with `ALL PASS`. If a file fails on your build, the script
tells you exactly which claim diverged — the contracts are the documentation.

Two practical notes:

- Always **pipe a whole file** into `tau` as shown (one file = one session).
  Typing the parts interactively works too, but the replay parts are designed
  to run end-to-end.
- The files are pure ASCII on purpose; the runner enforces this.

## SHA-256 in Tau

The hash function SHA-256 written as Tau lines, in nine `.tau`
files - and statements about it that the engine decides for ALL
inputs. The series ends with a small Lamport one-time signature, the
simplest of the hash-based signatures that are considered to hold
against quantum computers, checked by the same lines. Every claim is a
runnable query or run, and every file declares its expected outputs as a
machine-readable contract.

| Part | File | What it shows |
|------|------|---------------|
| 00 | `sha256_00_read_me_first.tau` | What "post-quantum" means for a hash function, and what it does not |
| 01 | `sha256_01_words.tau` | 32-bit words: addition that wraps, a rotation made of two shifts |
| 02 | `sha256_02_choose_and_majority.tau` | Ch and Maj, and what they mean bit by bit |
| 03 | `sha256_03_one_round.tau` | One round as a typed program: it loses nothing, and `solve` runs it backwards |
| 04 | `sha256_04_schedule.tau` | The message schedule, with a window that remembers |
| 05 | `sha256_05_one_block.tau` | A whole block as one run, compared with the published test values by the program itself |
| 06 | `sha256_06_for_all_inputs.tau` | Two spellings of the whole round are the same function; a rotation by 12 in place of 13 is not |
| 07 | `sha256_07_lamport_keys.tau` | A one-time key pair from four hashes |
| 08 | `sha256_08_lamport_check.tau` | A signature accepted, two forgeries refused |

The folder `sha256/` holds the input streams of the runs, the reference
computation `sha256/reference.py` (a small SHA-256 checked against
Python's `hashlib`; it writes the input streams and checks the values in
the headers of parts 05, 07 and 08: `python3 sha256/reference.py --check`), and three
extra questions over 2, 4 and 8 chained rounds that carry no contract.

### Running the SHA-256 series

You need a `tau` binary, as for the Nomic series above; this series was
developed against 0.7.0-alpha builds. Then:

```bash
# the whole series, checked against the contracts in each file header:
TAU_BIN=/path/to/tau ./sha256_run_all.sh

# a single part:
/path/to/tau -q < sha256_03_one_round.tau
```

Run the files from the repository root: parts 05, 07 and 08 read their
input streams from `sha256/`. `sha256_run_all.sh` compares the outputs
with the `EXPECTED-RESULTS` lines (as `nomic_run_all.sh` does) and with
two further contract kinds: `EXPECTED-FIELDS` (members of one record of
a run) and `EXPECTED-SOLVE` (the members a `solve` query prints).

What the series takes from outside the engine, and says so in the files:
the packing of a message into words, the round constants and the start
words are input data; the test values are the published ones (NIST). The block program
hashes messages of one block, up to 55 bytes. No query
decides whether a hash function or a signature scheme is secure - those
statements are textbook knowledge, marked as such in parts 00 and 07.

## Classic demos

Smaller stand-alone demos, from the early days of this repository:

- **Arithmetic as logic:** `4bit_binary_adder.tau` (+ `_io`, `_sbf` variants),
  `4bit_binary_substractor.tau`, `4bit_binary_multiplier.tau`, `logic_gates.tau`,
  `binary_encoding.tau`, `bitvector_tutorial.tau`
- **Abstract data types**: `adt_tutorial_basic.tau` - hands-on mechanics:
  aliases, tuples, solve (incl. --min/--max), inheritance, member paths,
  mixed algebras (sbf/bv/tau in one record), typed streams and their wire
  format, with rules of thumb. `adt_tutorial_advanced.tau` - the meaning
  layer: tuple equality as theorems, name binding in constants, guarantees
  over a structured space. Both self-checking (`nomic_run_all.sh`); need a
  2026-08-28+ build. Series part 11 tells the advanced story in context.
- **Tables with ADTs**: `adt_tables_basic.tau` - fixed tables as tuples
  of rows: cells by member path, lookups, proven totals incl. min/max,
  derived columns, functional updates. `adt_tables_advanced.tau` - growing
  tables: rows as facts, a table as ONE tau value (SELECT as meet), named
  queries and bounded folds, and an append-only ledger over tuple streams -
  the lattice dual of the constitutional ratchet. Both self-checking; need
  a 2026-09-02+ build.
- **Software Testing Done Right** (Turing and Tau): `testing_done_right.tau` -
  a verdict with a reason. A test
  is a pinned question; unsatisfiable is a theorem; the normalized remainder
  is the reason; valid is a refused sat; `solve` hands you the witness;
  smaller questions find the culprit; a repair is aimed at it and re-proved
  against the original intent; a rule about yesterday that could never bite
  in a question - and then a RUN: the witness over time, a run that refuses
  to start where a program would crash later, and the same yesterday-rule
  alive with a real past. Self-checking (verdicts + run outputs); no ADTs
  needed.
- **Self-reference:** `barber_demo_1.tau`, `barber_demo_2.tau` (Russell's barber,
  handled without paradox)
- **Temporal behavior:** `temporal_state_machine.tau`, `temporal_stability.tau`,
  `temporal_meta_prediction.tau`, `delayed_signal.tau`, `feedback_loop.tau`,
  `adaptive_memory_management.tau`
- **Applications:** `casino.tau` (provably fair gaming — see LICENSE)

The `io/` directory holds sample input streams (`.in` files) used by the
IO-variant demos.

These predate the tutorial series and carry no self-check contracts; run them
the same way (`tau -q < file.tau`). Some were written against older alpha
builds and may need small adjustments on current ones.

## Legacy: Tau Demo Runner

`tdr-0.5-windows-TAUMORROW.zip` is an archived Windows GUI runner for these
demos (C#, themes, syntax highlighting). It predates the current Tau builds
and is **no longer maintained** — kept for the archive only. Use the shell
workflow above instead.

## License

See [LICENSE](LICENSE) (v4.2): the Tau-Nomic Tutorial Series and the method
materials are free for research, education, verification and personal use;
any commercial use requires a written license from the author, except that
IDNI AG itself may use them within the network for which it publishes the
client software (section 5). The classic demos may in addition be used
commercially under the terms of section 6 of the license. Text and data
mining of the tutorial and method materials is reserved (section 11).

Tau Language itself is (c) IDNI AG under
[its own license](https://github.com/IDNI/tau-lang/blob/main/LICENSE.md).

(c) 2025-2026 Taumorrow (taumorrow@gmail.com)
