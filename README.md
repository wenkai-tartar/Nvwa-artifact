# Nüwa: A Generative Control Plane for AI Network Simulation

Nüwa, spelled `Nvwa` in repository paths, is a generative control plane for AI
network simulation. It targets large AI data-center simulations by generating
compact forwarding state for the simulated network, so the simulator can model
large topologies and AI communication workloads with lower initialization time
and memory overhead than conventional per-node routing-state construction.

This repository is the artifact for the paper "Nüwa: A Generative Control Plane
for AI Network Simulation." It contains the `Nvwa/` source tree, setup scripts,
experiment runners, plotting scripts, curated lightweight result data, and the
archived CSV inputs used to regenerate the final paper figures.

> [!IMPORTANT]
> Please reserve at least one week for artifact evaluation (AE), especially if
> you plan to run the full experiments or large individual data points.

This artifact reproduces the paper's experimental figures:

- Figure 1(a)-(c): memory-stage, memory-composition, and NodeBfs initialization
  profiling.
- Figure 8(a)-(c): topology-scale execution memory for FatTree, Dragonfly, and
  Torus.
- Figure 9(a)-(c): topology-scale initialization time.
- Figure 10(a)-(d): topology-scale execution time and FatTree total time.
- Figure 11(a)-(d): workload-size execution time.
- Figure 12(a)-(b): ATLAHS Dragonfly production workload.
- Figure 13(a)-(b): FatTree failure handling.
- Figure 14(a)-(d): non-minimal routing overhead.

## Contents

- [Artifact Contents](#artifact-contents)
- [Reproduction Modes](#reproduction-modes)
- [CloudLab Server Setup](#cloudlab-server-setup)
- [From Scratch](#from-scratch)
- [Quick Checks](#quick-checks)
- [Running Experiments](#running-experiments)
- [Lightweight Experiments](#lightweight-experiments)
- [Full Experiments](#full-experiments)
- [Running Individual Data Points](#running-individual-data-points)
- [Stopping Experiments](#stopping-experiments)
- [Plotting the Figures](#plotting-the-figures)
- [Appendix: Individual Lightweight Experiment Commands](#appendix-individual-lightweight-experiment-commands)
- [Appendix: Individual Full Experiment Commands](#appendix-individual-full-experiment-commands)

## Artifact Contents

The artifact has the following layout:

```bash
Nvwa-artifact/
  Nvwa/                         # Nüwa/ns-3 source tree
  scripts/                      # dependency, setup, and experiment scripts
  plots/                        # plotting scripts
  data/
    experiment_data/            # curated lightweight artifact CSV inputs
    archived_paper_data/        # archived final-paper CSV inputs
```

Use `data/experiment_data` for the reviewer-facing lightweight artifact results.
Use `data/archived_paper_data` when the goal is to reproduce the final paper
figures from the original paper CSV inputs without rerunning the longest
simulations.

## Reproduction Modes

The experiments in the original paper use large topologies and workloads. Some default
or paper-scale data points take hours or even days, which is impractical for the
artifact review process. To address this, the artifact uses a relatively lighter
workload. Although the numerical results may differ from the original paper, the
qualitative trends remain the same.

Even with the lighter workload, some large-scale data points can still take a long time to complete (e.g. fattree_k56_NodeBfs takes ~5 hours to complete). Therefore, for artifact review, we provide two reproduction modes:

- **Lightweight reproduction** runs small topology sizes, workload sizes, or
  trace lengths. These cases are intended to finish within 1 hour each on the recommended CloudLab machines. The numerical values can differ from the paper because the workload is smaller, but the expected trends are the
  same.
- **Full reproduction** runs the full-size experiment. These commands are
  much closer to the paper-scale workload, but they can take many hours or longer
  when run serially. Use this mode only when enough time and memory are
  available.

> [!IMPORTANT]
>  We do not recommend running multiple experiments simultaneously, as doing so may increase simulation time and the risk of out-of-memory (OOM) errors.

The original paper figures can be regenerated exactly from the archived CSV inputs:

```bash
bash plots/plot_figures.sh --full-data all
```

That path does not rerun the simulations; it reads `data/archived_paper_data`
and produces outputs under `results/full_data_figures/`.

## CloudLab Server Setup

Full large-scale experiments can require a server with more than 600 GB of memory.
If you already have access to a suitable machine, you can skip this section and
proceed directly to [From Scratch](#from-scratch).

For artifact review, we recommend using a high-memory bare-metal
node on CloudLab. Once the node is ready, SSH into it and follow the same setup
procedure described in [From Scratch](#from-scratch).

> [!NOTE]
> We do not provide a dedicated machine for artifact evaluation. Since the
> experiments are recommended to run exclusively on a single machine and can
> take a considerable amount of time to complete, sharing one server among
> multiple reviewers would likely lead to resource contention and scheduling
> difficulties. We therefore recommend that each reviewer provision a separate
> CloudLab node following the instructions below. We appreciate your
> understanding.

Recommended machine requirements:

- **Lightweight artifact review:** an Intel or AMD x86_64 Linux server with
  64GB RAM and 50GB free disk.
- **Full default reruns:** an Intel or AMD x86_64 Linux server with at least
  200GB free disk. Many full cases fit in 128-512GB RAM, but the largest
  paper-scale reruns may require about 600GB RAM.

All of the experiments in this artifact are single-threaded, so there is no
minimum CPU-core requirement for running one experiment data point. Newer or
faster cores reduce wall-clock time, and extra cores are only useful for the
build, OS overhead, or manually launching independent data points in parallel
(which is not recommended). The experiments are CPU-only and do not require a
GPU.

Recommended CloudLab node types:

- `r7525` on CloudLab Clemson: preferred CloudLab option for artifact review
  reruns; it provides 512GB RAM and local disk large enough for the artifact
  outputs.
- `d8545` on CloudLab Wisconsin: another suitable high-memory option with
  512GB RAM and NVMe storage, but only a small number of these nodes are
  available.

Lower-memory CloudLab nodes are not recommended as artifact-review defaults.
For example, 128GB and 192GB nodes can run the setup checks and explicitly
downsized experiments, but they are not suitable for the larger rerun subsets.

You can also check the current CloudLab node list for other options:
<https://docs.cloudlab.us/hardware.html>.


Suggested CloudLab flow:
```
1. Create an experiment with a single bare-metal node.
2. Select Ubuntu 24.04 as OS.
3. SSH to the allocated node and setup essential tools such as github.
```

## From Scratch

Once the machine is ready, follow the steps below to set up the artifact from scratch.

### 1. Clone the Repository

Clone the artifact repository and enter the repository root:

```bash
git clone git@github.com:wenkai-tartar/Nvwa-artifact.git
cd Nvwa-artifact
mkdir -p results
```

All commands below assume they are run from the repository root.

### 2. Install Dependencies

Install the Ubuntu packages required to build and run the artifact, including
`cmake`, compilers, ns-3 dependencies, Python, and Matplotlib:

```bash
bash scripts/install_ubuntu_deps.sh
```

Verify that CMake is available:

```bash
cmake --version
```

### 3. Build Optimized Binaries

Run the setup script:

```bash
bash scripts/setup_environment.sh
```

This builds the optimized standalone `Nvwa` ns-3 tree. After this step, run the
quick checks below, then use the lightweight or full reproduction commands for
the figures you want to regenerate. Setup logs are written under
`results/setup_<RUN_ID>/logs/`.

## Quick Checks

Use these two commands as the artifact-level sanity check. They are the intended
reviewer-facing replacement for per-experiment smoke tests.

```bash
bash scripts/check_environment.sh
bash scripts/kick_the_tires.sh
```

`check_environment.sh` verifies the checkout layout, required system tools,
Python plotting packages, shell-script syntax, Nvwa helper imports, and the
optimized constructor binary produced by `scripts/setup_environment.sh`.

`kick_the_tires.sh` runs two tiny representative experiment paths. It also renders Figure 1(c) from the fresh profiling output. The results are written under `results/kick_the_tires_<RUN_ID>/`.

The kick-the-tires result directory includes:

- `data/experiment_1.csv`
- `data/experiment_3_summary.csv`
- `data/experiment_3_time_profile.csv`
- `data/experiment_3_time_breakdown.csv`
- `figures/figure1c/figure1c.pdf`

### Non-Minimal Routing Correctness

After building, run the four reviewer-reported small cases:

```bash
cd Nvwa
python3 src/datacenter/experiments/correctness_check.py nonminimal \
  --h 2 --d 5 --torus-stages 1,2 --retries 1
```

The runner compares Dragonfly Valiant/UGAL and Torus Detour stages 1/2 against
RuleBased using identical UDP OnOff workloads. Its `allreduce` option selects
constructor ring traffic and the explicit baseline `ring-allreduce` mode:
one flow per host to its next neighbor, with
`max(1, dataSize / hostCount) * 2 * (hostCount - 1)` bytes per flow.
The `flows` option selects the baseline `udp-flows` mode to match constructor
source/destination selection. Both sides use 1000-byte application packets at
100Gbps, sources active from 1s to 5s and sinks from 0s to 5.5s.
Legacy baseline `allreduce` (graph traffic) and `flows` (TCP BulkSend) modes are
retained for existing experiments and are not used by these comparisons.

Logs and trace diffs are under `Nvwa/results/correctness/`; packet traces are
under `Nvwa/src/datacenter/examples/traces/`. Success requires matching packet
trace lines after excluding comments and blank lines. To test larger scales,
set `--h 2,4,6 --d 5,10,15`.

## Running Experiments

Each individual experiment script prints a resource summary when it finishes,
including on failure. No additional per-figure command is needed; the table
below maps experiment scripts to their figures. The summary includes:

- `resource_elapsed_s`: elapsed wall time for this script invocation, including
  setup and builds when enabled.
- `resource_peak_rss_gib`: the highest GNU `time` maximum RSS across commands
  launched by the experiment runner, including their waited-for child processes.
  This is the largest process peak, not the sum of data-point peaks or the
  simultaneous memory of the entire process tree. Existing per-data-point CSV
  measurements are retained.
- `resource_exit_code`, the result directory, and the generated CSV paths.
  A figure directory is reported if the experiment generated one; otherwise use
  the plotting commands below.

The same information is saved to `resource_summary.json` in the experiment
result directory. Per-command measurements and a copy of each invocation summary
are preserved under `resource_usage.*/`. Missing or interrupted measurements
are marked with `resource_measurement_complete=0`, rather than reported as zero
memory. The resource wrapper preserves the experiment exit status. GNU `time`
is installed by `scripts/install_ubuntu_deps.sh`.

This also works when an experiment is launched by the lightweight or full suite.
The summary measures only the current invocation: resumed runs do not reuse
resource measurements from skipped data points, and a suite that skips an entire
completed experiment does not print a new measurement for it.

This artifact contains the experiments described in the paper. The table below maps each experiment to the corresponding figures.


<table>
  <thead>
    <tr>
      <th width="60%">Experiment</th>
      <th width="40%">Figures</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="#experiment-1-fattree-ring-allreduce-performance">Experiment 1: FatTree Ring AllReduce</a></td>
      <td>Figure 1(a), Figure 8(a), Figure 9(a), Figure 10(a), Figure 10(d)</td>
    </tr>
    <tr>
      <td><a href="#experiment-2-fattree-ring-allreduce-memory-profiling">Experiment 2: FatTree Memory Profile</a></td>
      <td>Figure 1(b)</td>
    </tr>
    <tr>
      <td><a href="#experiment-3-nodebfs-initialization-time-profiling">Experiment 3: NodeBfs Initialization Profile</a></td>
      <td>Figure 1(c)</td>
    </tr>
    <tr>
      <td><a href="#experiment-4-dragonfly-ring-allreduce-performance">Experiment 4: Dragonfly Ring AllReduce</a></td>
      <td>Figure 8(b), Figure 9(b), Figure 10(b)</td>
    </tr>
    <tr>
      <td><a href="#experiment-5-torus-ring-allreduce-performance">Experiment 5: Torus Ring AllReduce</a></td>
      <td>Figure 8(c), Figure 9(c), Figure 10(c)</td>
    </tr>
    <tr>
      <td><a href="#experiment-6-atlahs-production-workload-on-dragonfly">Experiment 6: ATLAHS Production Workload</a></td>
      <td>Figure 12(a)-(b)</td>
    </tr>
    <tr>
      <td><a href="#experiment-7-workload-size-ring-allreduce-performance">Experiment 7: Workload-Size AllReduce</a></td>
      <td>Figure 11(a)-(d)</td>
    </tr>
    <tr>
      <td><a href="#experiment-8-fattree-failure-handling">Experiment 8: FatTree Failure Handling</a></td>
      <td>Figure 13(a)-(b)</td>
    </tr>
    <tr>
      <td><a href="#experiment-9-non-minimal-routing-overhead">Experiment 9: Non-Minimal Routing</a></td>
      <td>Figure 14(a)-(d)</td>
    </tr>
  </tbody>
</table>

Each experiment supports two execution modes: lightweight and full.

### Lightweight Experiments

Run this command after completing [From Scratch](#from-scratch) and
[Quick Checks](#quick-checks). It runs the lightweight versions of Experiments
1-9 sequentially and plots the corresponding figures at the end:

On a recommended CloudLab node, the full lightweight suite typically takes about
2-3 hours end-to-end. Individual lightweight experiments are intended to finish
within about 1 hour each.

Because the run can continue for a long time, start a `tmux` session first and
run the command inside that session:

```bash
tmux new -s nvwa-lightweight
bash scripts/run_lightweight_experiments.sh
```

Detach from the session with `Ctrl-b` then `d`, and later reattach with:

```bash
tmux attach -t nvwa-lightweight
```

If you are not using `tmux`, run the same experiment command directly:

```bash
bash scripts/run_lightweight_experiments.sh
```

The data files are written under
`results/lightweight_experiments_<RUN_ID>/data/`, and the generated figures are written under
`results/lightweight_experiments_<RUN_ID>/figures/`. Set `PLOT_AFTER=0` to run
only the experiments without plotting. Re-running the same command resumes the
latest lightweight suite and skips experiments that already completed
successfully; use `--rerun-all` to run all selected experiments again.

To run only a subset of the lightweight experiments, pass experiment IDs:

```bash
bash scripts/run_lightweight_experiments.sh 1 4 5
```

To force a fresh run of the selected lightweight experiments:

```bash
bash scripts/run_lightweight_experiments.sh --rerun-all
```

For single-experiment reruns or debugging, see
[Appendix: Individual Lightweight Experiment Commands](#appendix-individual-lightweight-experiment-commands).

### Full Experiments

Run this command for the full experiments:

The full run can take many hours or longer, so start a `tmux` session first and
run the command inside that session:

```bash
tmux new -s nvwa-full
bash scripts/run_full_experiments.sh
```

The table below gives the observed runtime from a serial CloudLab Clemson
`r7525` run. It uses the OOM-avoidance settings shown below, so the high-risk
`NodeBfs` points are not included in the runtime estimate. Runtime can vary with
CPU load, storage, and trace download speed.

| Experiment | Full workload covered by the estimate | Observed runtime |
| --- | --- | --- |
| Experiment 1: FatTree Ring AllReduce | 21 completed data points; excludes `NodeBfs k=56` | About 24 h 52 min |
| Experiment 2: FatTree Memory Profile | 3 data points | About 1 min |
| Experiment 3: NodeBfs Initialization Profile | 3 data points | Under 1 min |
| Experiment 4: Dragonfly Ring AllReduce | 14 completed data points; excludes `NodeBfs h=14` | About 20 h 31 min |
| Experiment 5: Torus Ring AllReduce | 14 data points | About 26 h 20 min |
| Experiment 6: ATLAHS Production Workload | Default LLaMA trace, 2 routing data points | Under 1 min, plus trace download time |
| Experiment 7: Workload-Size AllReduce | 36 data points | About 11 h 42 min |
| Experiment 8: FatTree Failure Handling | 14 completed data points; excludes `NodeBfs k=56` | About 7 h 43 min |
| Experiment 9: Non-Minimal Routing | 36 data points | About 20 h 48 min |
| Total | Experiments 1-9 with the high-risk points skipped | About 112 h |


**Warning: on the CloudLab Clemson `r7525` node type, the largest topology-scale `NodeBfs` data points can run out of memory.**
The observed high-risk points are:

| Experiment | Data point | Skip variable |
| --- | --- | --- |
| Experiment 1: FatTree Ring AllReduce | `NodeBfs k=56` | `NODEBFS_K_VALUES` |
| Experiment 4: Dragonfly Ring AllReduce | `NodeBfs h=14` | `NODEBFS_H_VALUES` |
| Experiment 8: FatTree Failure Handling | `NodeBfs k=56`, `failure_rate=0.001` | `BFS_K_VALUES` |

Experiment 8 does not run `NodeBfs k=64` by default. If you manually enable larger `NodeBfs` FatTree failure points such as `k=64`, expect substantially higher memory use and a likely OOM on `r7525`.

To skip these high-risk points and continue with the rest of the full suite on `r7525`, run:

```bash
NODEBFS_K_VALUES="8,16,24,32,40,48" \
NODEBFS_H_VALUES="2,4,6,8,10" \
BFS_K_VALUES="8,16,24,32,40,48" \
  bash scripts/run_full_experiments.sh
```

You can detach from the session with `Ctrl-b` then `d`, and later reattach with:

```bash
tmux attach -t nvwa-full
```

If you are not using `tmux`, run the same experiment command directly:

```bash
bash scripts/run_full_experiments.sh
```

This runs Experiments 1-9 sequentially and plots the corresponding figures at
the end. It writes data files under `results/full_experiments_<RUN_ID>/data/` and
figures under `results/full_experiments_<RUN_ID>/figures/`. Set `PLOT_AFTER=0`
to run only the experiments without plotting. Re-running the same command
resumes the latest full suite and skips experiments that already completed
successfully; use `--rerun-all` to run all selected experiments again.

Experiment 6 downloads a public ATLAHS trace when `ATLAHS_TRACE` is not set.
The default trace is a small LLaMA trace, so the default full-suite run validates
the trace replay pipeline but does not numerically match the paper-scale Figure
12 run. Reviewers who want to rerun the paper-scale Figure 12 workload should
choose a larger trace explicitly; see
[Paper-Scale Experiment 6 Trace](#paper-scale-experiment-6-trace).

The full run generates complete result sets,
but it can take many hours or longer when run serially. To run only a subset,
pass experiment IDs:

```bash
bash scripts/run_full_experiments.sh 1 4 5
```

To force a fresh run of the selected full experiments:

```bash
bash scripts/run_full_experiments.sh --rerun-all
```

For single-experiment full reruns or debugging, see
[Appendix: Individual Full Experiment Commands](#appendix-individual-full-experiment-commands).
For the exact final paper figure values, use
`bash plots/plot_figures.sh --full-data all` with the archived CSV inputs.

## Stopping Experiments

To stop currently running experiments launched from this artifact directory:

```bash
bash scripts/stop_experiments.sh
```

## Plotting the Figures

The one-command experiment scripts generate figures automatically. After
`bash scripts/run_lightweight_experiments.sh`, figures are in
`results/lightweight_experiments_<RUN_ID>/figures/`. After
`bash scripts/run_full_experiments.sh`, figures are in
`results/full_experiments_<RUN_ID>/figures/`.

If you set `PLOT_AFTER=0` or want to regenerate figures from fresh experiment
outputs, run:

```bash
bash plots/plot_figures.sh all
```

To regenerate only selected experiment figures, for example:

```bash
bash plots/plot_figures.sh 1 4 5
```

To plot directly from the included lightweight data files without rerunning
experiments:

```bash
bash plots/plot_figures.sh --lightweight-data all
```

This reads `data/experiment_data/` and writes figures under
`data/experiment_data/figures/`.

To plot directly from the included full paper data files without rerunning
experiments:

```bash
bash plots/plot_figures.sh --full-data all
```

This reads `data/archived_paper_data/` and writes figures under
`results/full_data_figures/`.

### Running Individual Data Points

To run only one single data point of an experiment, start from the corresponding
single-experiment command in
[Appendix: Individual Lightweight Experiment Commands](#appendix-individual-lightweight-experiment-commands)
or [Appendix: Individual Full Experiment Commands](#appendix-individual-full-experiment-commands),
then set the parameters below to one value each. Use `REPEATS=1 SKIP_BUILD=1`
for quick reruns after the environment has already been built.
A data point is one combination of the parameter values listed for that
experiment.

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 1 FatTree Ring AllReduce | Routing system | `RUN_GLOBAL`, `RUN_NODEBFS`, `RUN_RULEBASED` | all enabled | all enabled |
| 1 FatTree Ring AllReduce | FatTree scale for ns-3/Global | `GLOBAL_K_VALUES` | `8,16` | `8,16,24` |
| 1 FatTree Ring AllReduce | FatTree scale for ns-3-dc/NodeBfs | `NODEBFS_K_VALUES` | `8,16` | `8,16,24,32,40,48,56` |
| 1 FatTree Ring AllReduce | FatTree scale for Nvwa/RuleBased | `RULEBASED_K_VALUES` | `8,16` | `8,16,24,32,40,48,56,64,72,80,88,96` |
| 1 FatTree Ring AllReduce | Workload size | `DATA_SIZE` | `1048576` | `1048576` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 2 FatTree Memory Profiling | Routing system | `--routings`, or `ROUTINGS` | `NodeBfs` | `NodeBfs` |
| 2 FatTree Memory Profiling | FatTree scale for ns-3/Global | `GLOBAL_K_VALUES` | not run by default | `4,8,16` if Global is enabled |
| 2 FatTree Memory Profiling | FatTree scale for ns-3-dc/NodeBfs | `NODEBFS_K_VALUES` | `4,8,16` | `4,8,16` |
| 2 FatTree Memory Profiling | FatTree scale for Nvwa/RuleBased | `RULEBASED_K_VALUES` | not run by default | `4,8,16` if RuleBased is enabled |
| 2 FatTree Memory Profiling | Workload size | `DATA_SIZE` | `1048576` | `1048576` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 3 NodeBfs Initialization Time Profiling | Routing system | `ROUTINGS` | `NodeBfs` | `NodeBfs` |
| 3 NodeBfs Initialization Time Profiling | FatTree scale | `K_VALUES` | `4,8,16` | `4,8,16` |
| 3 NodeBfs Initialization Time Profiling | Workload size | `DATA_SIZE` | `1048576` | `1048576` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 4 Dragonfly Ring AllReduce | Routing system | `RUN_GLOBAL`, `RUN_NODEBFS`, `RUN_RULEBASED` | all enabled | all enabled |
| 4 Dragonfly Ring AllReduce | Dragonfly scale for ns-3/Global | `GLOBAL_H_VALUES` | `2,4` | `2,4,6` |
| 4 Dragonfly Ring AllReduce | Dragonfly scale for ns-3-dc/NodeBfs | `NODEBFS_H_VALUES` | `2,4` | `2,4,6,8,10,14` |
| 4 Dragonfly Ring AllReduce | Dragonfly scale for Nvwa/RuleBased | `RULEBASED_H_VALUES` | `2,4` | `2,4,6,8,10,14` |
| 4 Dragonfly Ring AllReduce | Workload size | `DATA_SIZE` | `1048576` | `1048576` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 5 Torus Ring AllReduce | Routing system | `RUN_GLOBAL`, `RUN_NODEBFS`, `RUN_RULEBASED` | all enabled | all enabled |
| 5 Torus Ring AllReduce | Torus scale for ns-3/Global | `GLOBAL_D_VALUES` | `5` | `5,10` |
| 5 Torus Ring AllReduce | Torus scale for ns-3-dc/NodeBfs | `NODEBFS_D_VALUES` | `5,10` | `5,10,15,20,25,30` |
| 5 Torus Ring AllReduce | Torus scale for Nvwa/RuleBased | `RULEBASED_D_VALUES` | `5,10` | `5,10,15,20,25,30` |
| 5 Torus Ring AllReduce | ns-3-dc Torus routing name | `TORUS_NODEBFS_ROUTING` | `NodeBfsWithHost` | `NodeBfsWithHost` |
| 5 Torus Ring AllReduce | Workload size | `DATA_SIZE` | `1048576` | `1048576` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 6 ATLAHS Production Workload | Routing system | `ROUTINGS` | `RuleBased,NodeBfs` | `RuleBased,NodeBfs` |
| 6 ATLAHS Production Workload | Dragonfly scale | `DRAGONFLY_H_VALUES` | `auto` | `auto` |
| 6 ATLAHS Production Workload | Trace source | `ATLAHS_TRACE`, `ATLAHS_TRACE_URL`, `ATLAHS_TRACE_CACHE_DIR` | default LLaMA trace | default LLaMA trace; use the Grok N256 trace below for paper-scale Figure 12 |
| 6 ATLAHS Production Workload | Converted trace size | `ATLAHS_CONVERT_MAX_FLOWS` | `5000` | `0` (no truncation) |
| 6 ATLAHS Production Workload | Replay trace size | `TRAFFIC_TRACE_MAX_FLOWS` | `5000` | `0` (no truncation) |
| 6 ATLAHS Production Workload | Binary-trace conversion cap per rank | `ATLAHS_MAX_FLOWS_PER_RANK` | `16` | `200` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 7 Workload-Size Ring AllReduce | Topology family | `RUN_DRAGONFLY`, `RUN_FATTREE` | both enabled | both enabled |
| 7 Workload-Size Ring AllReduce | Dragonfly scale | `DRAGONFLY_H_VALUES` | `4,6` | `4,6` |
| 7 Workload-Size Ring AllReduce | FatTree scale | `FATTREE_K_VALUES` | `16,24` | `16,24` |
| 7 Workload-Size Ring AllReduce | Workload size | `DATA_SIZE_VALUES` | `1048576,8388608` | `1048576,8388608,16777216,67108864,134217728` |
| 7 Workload-Size Ring AllReduce | Dragonfly `h=6` workload override | `DRAGONFLY_H6_DATA_SIZE_VALUES` | unused when `DATA_SIZE_VALUES` is set | `1048576,8388608,16777216` if `DATA_SIZE_VALUES` is unset |
| 7 Workload-Size Ring AllReduce | Routing system | `ROUTINGS` | `RuleBased` | `NodeBfs,RuleBased` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 8 FatTree Failure Handling | Nvwa/RuleBased FatTree scale | `K_VALUES` | `8,16` | `8,16,24,32,40,48,56,64` |
| 8 FatTree Failure Handling | BFS FatTree scale | `BFS_K_VALUES` | `8,16` | `8,16,24,32,40,48,56` |
| 8 FatTree Failure Handling | Failure rate | `FAILURE_RATES` | `0.001` | `0.001` |
| 8 FatTree Failure Handling | Nvwa routing name | `ROUTING` | `RuleBased` | `RuleBased` |
| 8 FatTree Failure Handling | BFS routing name | `BFS_ROUTING` | `NodeBfs` | `NodeBfs` |
| 8 FatTree Failure Handling | Run BFS comparison | `RUN_BFS` | `1` | `1` |

| Experiment | Data point parameter | Variable(s) to set | Lightweight suite values | Full/default values |
| --- | --- | --- | --- | --- |
| 9 Non-Minimal Routing | Routing group | `ONLY_GROUPS` | `dragonfly_valiant,torus_detour1` | `dragonfly_valiant,dragonfly_ugal,torus_detour1,torus_detour2` |
| 9 Non-Minimal Routing | Dragonfly scale | `H_VALUES` | `2,4` | `2,4,6,8,10` |
| 9 Non-Minimal Routing | Torus scale | `D_VALUES` | `5` | `5,10,15,20` |
| 9 Non-Minimal Routing | Workload size | `DATA_SIZE`, `FLOW_SIZE` | `1048576` | `1048576` |

For example, this runs one Experiment 5 Torus data point: Nvwa/RuleBased at
`TR10`.

```bash
RUN_GLOBAL=0 \
RUN_NODEBFS=0 \
RUN_RULEBASED=1 \
RULEBASED_D_VALUES="10" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment3_torus_ring_allreduce.sh
```

This runs one Experiment 7 workload-size data point: Nvwa/RuleBased on `FT16`
with an 8MB workload.

```bash
RUN_DRAGONFLY=0 \
RUN_FATTREE=1 \
FATTREE_K_VALUES="16" \
DATA_SIZE_VALUES="8388608" \
ROUTINGS="RuleBased" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment8_workload_size_allreduce.sh
```

After running an individual data point, generate the corresponding figure outputs
with the README experiment ID:

```bash
bash plots/plot_figures.sh <EXPERIMENT_ID>
```

Some script names keep legacy numbering, so use the experiment IDs from the
table above when plotting. For example, Torus Ring AllReduce is Experiment 5 in
this README even though its script is named
`scripts/run_experiment3_torus_ring_allreduce.sh`.

## Appendix: Individual Lightweight Experiment Commands

These commands are useful when rerunning or debugging a single experiment group.
After one individual experiment, generate the corresponding figure outputs with:

```bash
bash plots/plot_figures.sh <EXPERIMENT_ID>
```

For example, after Experiment 1:

```bash
bash plots/plot_figures.sh 1
```

### Experiment 1: FatTree Ring AllReduce Performance

```bash
GLOBAL_K_VALUES="8,16" \
NODEBFS_K_VALUES="8,16" \
RULEBASED_K_VALUES="8,16" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment1_fattree_ring_allreduce.sh
```

### Experiment 2: FatTree Ring AllReduce Memory Profiling

```bash
NODEBFS_K_VALUES="4,8,16" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment4_fattree_memory_profile.sh --routings NodeBfs
```

### Experiment 3: NodeBfs Initialization Time Profiling

```bash
K_VALUES="4,8,16" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment7_nodebfs_initialization_time_profile.sh
```

### Experiment 4: Dragonfly Ring AllReduce Performance

```bash
DRAGONFLY_H_VALUES="2,4" \
GLOBAL_H_VALUES="2,4" \
NODEBFS_H_VALUES="2,4" \
RULEBASED_H_VALUES="2,4" \
SKIP_BUILD=1 \
  bash scripts/run_experiment2_dragonfly_ring_allreduce.sh
```

### Experiment 5: Torus Ring AllReduce Performance

The lightweight Torus run keeps the expensive global-routing case at `d=5` and
uses `d=5,10` for the Nvwa and NodeBfs cases.

```bash
TORUS_D_VALUES="5,10" \
GLOBAL_D_VALUES="5" \
NODEBFS_D_VALUES="5,10" \
RULEBASED_D_VALUES="5,10" \
SKIP_BUILD=1 \
  bash scripts/run_experiment3_torus_ring_allreduce.sh
```

### Experiment 6: ATLAHS Production Workload on Dragonfly

This command truncates the external ATLAHS trace for a lightweight run. If the
trace has not already been cached, the first run may spend extra time
downloading it.

```bash
ATLAHS_CONVERT_MAX_FLOWS=5000 \
ATLAHS_MAX_FLOWS_PER_RANK=16 \
TRAFFIC_TRACE_MAX_FLOWS=5000 \
ROUTINGS="RuleBased,NodeBfs" \
SKIP_BUILD=1 \
  bash scripts/run_experiment6_atlahs_dragonfly_production_workload.sh
```

### Experiment 7: Workload-Size Ring AllReduce Performance

This lightweight run keeps the four Figure 11 panel topologies, but limits the
workload sweep to 1MB and 8MB and runs the Nvwa routing series.

```bash
DRAGONFLY_H_VALUES="4,6" \
FATTREE_K_VALUES="16,24" \
DATA_SIZE_VALUES="1048576,8388608" \
ROUTINGS="RuleBased" \
REPEATS=1 SKIP_BUILD=1 \
  bash scripts/run_experiment8_workload_size_allreduce.sh
```

### Experiment 8: FatTree Failure Handling

Failure correctness and performance comparisons explicitly use `loadBalance=kByHash`
(the constructor also accepts the alias `kHash`) on every topology dimension.
Both RuleBased and BFS read the same configuration; failure exceptions also
select ports by flow hash. These comparisons require matching port-selection
policies for exact packet-trace agreement. Hash configurations use the
`fattree_hash_` filename prefix to avoid overwriting other experiment inputs.

To rerun the reviewer-reported failure correctness case after building:

```bash
(cd Nvwa && python3 src/datacenter/experiments/correctness_check.py failure \
  --k 8 --rates 0.001 --retries 1)
```

Existing performance CSVs have not been regenerated by this configuration change.
Use a fresh result directory for individual reruns, or force the suite to rerun
Experiment 8 with `bash scripts/run_lightweight_experiments.sh --rerun-all 8`.


```bash
K_VALUES="8,16" \
BFS_K_VALUES="8,16" \
FAILURE_RATES="0.001" \
SKIP_BUILD=1 \
  bash scripts/run_experiment9_fattree_failure_handling.sh
```

### Experiment 9: Non-Minimal Routing Overhead

**Torus shortest-path baseline (Figure 14).** The Torus comparison uses
`NodeBfsWithHost` as its shortest-path baseline. In this topology, all nodes
reside at level 0 and serve as both communication endpoints and forwarding
nodes. Standard `NodeBfs` treats level-0 nodes as terminal hosts and does not
expand BFS through them, leaving routes to non-neighbor destinations missing.
`NodeBfsWithHost` allows these nodes to participate in BFS traversal and
constructs the required multi-hop shortest-path routes. The runner therefore
intentionally uses `NodeBfsWithHost` for the Torus baseline.

```bash
ONLY_GROUPS="dragonfly_valiant,torus_detour1" \
H_VALUES="2,4" \
D_VALUES="5" \
SKIP_BUILD=1 \
  bash scripts/run_experiment10_nonminimal_routing.sh
```

## Appendix: Individual Full Experiment Commands

These commands run the default artifact sweeps used by
`scripts/run_full_experiments.sh`. After one individual experiment, generate the
corresponding figure outputs with:

```bash
bash plots/plot_figures.sh <EXPERIMENT_ID>
```

| Experiment | Full command |
| --- | --- |
| 1 | `bash scripts/run_experiment1_fattree_ring_allreduce.sh` |
| 2 | `bash scripts/run_experiment4_fattree_memory_profile.sh` |
| 3 | `bash scripts/run_experiment7_nodebfs_initialization_time_profile.sh` |
| 4 | `bash scripts/run_experiment2_dragonfly_ring_allreduce.sh` |
| 5 | `bash scripts/run_experiment3_torus_ring_allreduce.sh` |
| 6 | `bash scripts/run_experiment6_atlahs_dragonfly_production_workload.sh` |
| 7 | `bash scripts/run_experiment8_workload_size_allreduce.sh` |
| 8 | `bash scripts/run_experiment9_fattree_failure_handling.sh` |
| 9 | `bash scripts/run_experiment10_nonminimal_routing.sh` |

### Paper-Scale Experiment 6 Trace

Experiment 6 can use different ATLAHS trace files. Set `ATLAHS_TRACE_URL` when
the script should download a trace, or set `ATLAHS_TRACE` when the trace already
exists locally. The runner accepts ATLAHS/LogGOPSim `.bin` files, ATLAHS `.goal`
files, and already converted Nvwa `.csv` traces. Binary and GOAL inputs are
converted to CSV under the experiment results directory, so plan disk space for
both the downloaded input and the converted trace. The default script chooses the
small LLaMA trace below because it is quick to download and practical for
resource-limited artifact review. It is not the trace used for the paper-scale
Figure 12 result.

| Trace choice | How to select it | Disk and memory requirement | Expected run |
| --- | --- | --- | --- |
| Default LLaMA trace | Leave `ATLAHS_TRACE` and `ATLAHS_TRACE_URL` unset | About `241872936` bytes, roughly 231 MiB. The converted CSV is small for the default run. | `auto` selects `h=2`; this validates trace replay but does not match Figure 12 numerically. |
| Grok314B N256 binary trace | Set `ATLAHS_TRACE_URL` to the Grok URL below, or set `ATLAHS_TRACE` to a local `grok.bin` | About `36732921464` bytes, roughly 34.2 GiB, for the `.bin` download. Keep at least 50 GiB free in a scratch directory for the binary, converted sampled CSV, and logs. The full unbounded CSV can be much larger, so use substantially more scratch space if removing the per-rank sample cap. | With `ATLAHS_MAX_FLOWS_PER_RANK=200`, the run emits about 409,600 flows, `auto` selects `h=5`, and the generated Figure 12 is comparable to the paper-scale archived data. |

The Grok N256 trace URL is:

```text
http://storage2.spcl.ethz.ch/traces/ai/grok/Grok314B_N256_GPU1024_TP4_PP1_CP1_VP1_EP8_ETP4_GBS2048/grok.bin
```

Put this large file under a scratch directory, not inside the git checkout. The
download is resumable because the experiment script uses `curl -C -`. The
sampled paper-scale Figure 12 run has modest constructor memory in the archived
data, about 2.1 GiB peak for the NodeBfs case, but reserve at least 16 GiB of
free RAM and avoid running it concurrently with other large experiments. If the
server does not have enough disk space for the Grok binary, use the default
LLaMA trace for a pipeline check, or regenerate the exact paper figure from the
archived CSV inputs with `bash plots/plot_figures.sh --full-data all`.

To manually run paper-scale Experiment 6 from the artifact root:

```bash
tmux new -s nvwa-exp6-grok

SCRATCH=/path/to/scratch/nvwa-atlahs
mkdir -p "${SCRATCH}"

ATLAHS_TRACE_CACHE_DIR="${SCRATCH}" \
ATLAHS_TRACE_URL="http://storage2.spcl.ethz.ch/traces/ai/grok/Grok314B_N256_GPU1024_TP4_PP1_CP1_VP1_EP8_ETP4_GBS2048/grok.bin" \
ATLAHS_TRACE_FORMAT=bin \
ATLAHS_CONVERT_MAX_FLOWS=0 \
ATLAHS_MAX_FLOWS_PER_RANK=200 \
TRAFFIC_TRACE_MAX_FLOWS=0 \
DRAGONFLY_H_VALUES=auto \
ROUTINGS="RuleBased,NodeBfs" \
SKIP_BUILD=1 \
  bash scripts/run_full_experiments.sh --rerun-all 6
```

If the Grok trace has already been downloaded, point `ATLAHS_TRACE` at the local
file instead of setting `ATLAHS_TRACE_URL`:

```bash
ATLAHS_TRACE=/path/to/grok.bin \
ATLAHS_TRACE_FORMAT=bin \
ATLAHS_CONVERT_MAX_FLOWS=0 \
ATLAHS_MAX_FLOWS_PER_RANK=200 \
TRAFFIC_TRACE_MAX_FLOWS=0 \
DRAGONFLY_H_VALUES=auto \
ROUTINGS="RuleBased,NodeBfs" \
SKIP_BUILD=1 \
  bash scripts/run_full_experiments.sh --rerun-all 6
```
