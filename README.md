# clingo-diverse

Generate diverse answer sets for clingo based on XORs solving.

`clingo-diverse` is a [clingo](https://potassco.org/clingo/) application. It
solves an ASP program like plain `clingo`, but registers a propagator that
adds random XOR/parity constraints over the program's atoms before search
starts. Those constraints filter the solution space down to a random subset
of it, redirecting the search to a different region than `clingo` would
otherwise settle into first. From there, clasp enumerates answer sets exactly
as it normally would, just from within that filtered-down subset -- so the
resulting models are a more diverse sample of the program's answer sets than
plain enumeration would give you.

It's a lightweight, sampling-focused take on the same underlying idea as
Potassco's [xorro](https://github.com/potassco/xorro) system: random XOR
constraints, checked via a solver propagator, redirect the search to a
different region of the solution space. Unlike xorro, this version doesn't
let you declare XOR constraints inside your own ASP encoding -- the
propagator generates and applies them itself, with no special encoding
syntax required.

## Install

```
pip install -e .
```

This installs the `clingo-diverse` command (and the `clingo_diverse` Python
package) alongside its only dependency, `clingo`.

## Usage

```
clingo-diverse [options] [files]
```

It's a drop-in replacement for `clingo` -- same encoding/instance files,
same options (e.g. `-n <models>`, `--seed`, `--const`). No extra setup or
options are needed to get a diverse sample of answer sets: the propagator
figures out the eligible atoms from the grounded program and the number of
XOR constraints to generate on its own.

### Options

Beyond clingo's own options, `clingo-diverse` adds:

- `--plain` -- disable the XOR propagator and fall back to plain ASP
  solving. Useful for comparing diverse solving against normal clingo
  enumeration on the same encoding.
- `--xors=<n>` -- fix the number of random XOR/parity constraints
  generated per solving thread instead of letting it auto-estimate from
  the program size. More constraints narrow the search further (and can
  push an otherwise-satisfiable program to UNSAT); fewer constraints
  loosen it. `0` (the default) auto-estimates.
- `--xor-atoms=<name>/<arity>` -- project the XOR constraints onto atoms
  of this predicate only, discarding every other atom in the program from
  consideration. Repeatable, to project onto several predicates at once
  (e.g. `--xor-atoms=assign/2 --xor-atoms=color/1`). Useful when an
  encoding has auxiliary/bookkeeping atoms that shouldn't influence which
  answer sets look "different" from each other. Default: every atom in
  the grounded program is eligible.

### Examples

```
clingo-diverse -n 4 examples/choice_rule.lp
```

`examples/choice_rule.lp` is the main, start-here example: a bare choice
rule with no constraints at all (every subset of `p(1..10)` is a valid
answer set). With nothing else in the encoding to get in the way, it's the
clearest place to see what the XOR constraints alone do to the sampled
answer sets -- compare it against `clingo-diverse --plain examples/choice_rule.lp`
to see plain enumeration on the same encoding.

`examples/` also has a few more small instances with many valid answer sets
each, useful for sanity-checking that diverse solving spreads answer sets
out rather than clustering around similar ones:

- `graph_coloring.lp` -- 3-coloring of a 6-node graph.
- `n_queens.lp` -- classic 8-queens (92 solutions).
- `independent_set.lp` -- independent sets of size >= 4 on a 10-node graph
  (20 solutions).
- `subset_sum.lp` -- subsets of 10 weighted items whose total weight falls
  in a given range.

## How it works

`clingo_diverse.propagator.XORPropagator` builds one random parity
constraint per XOR (a random subset of the eligible solver literals plus a
random target parity) for each solving thread during `init()`, then checks
each candidate total assignment against those constraints in `check()`. On
a mismatch it hands clasp a nogood and lets clasp's own propagation and
backtracking take it from there — the propagator itself never directly
interferes with clasp's search.

### A note on UNSAT

Because the XOR constraints are random, they can end up inconsistent with
the encoding: it's possible for every answer set the encoding would
otherwise allow to fail every generated parity constraint, leaving no
answer set that satisfies both at once. When that happens `clingo-diverse`
reports UNSAT even though the underlying encoding is satisfiable on its
own -- that's an expected side effect of XOR-based diverse solving, not a
bug in the encoding. If you hit it, try rerunning (a fresh random draw of
constraints), lowering `--xors`, or using `--plain` to confirm the
encoding itself is satisfiable.
