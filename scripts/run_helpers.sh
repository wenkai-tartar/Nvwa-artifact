#!/usr/bin/env bash

ae_utc_timestamp() {
  date -u +%Y%m%dT%H%M%S%NZ
}

ae_init_results_dir() {
  local prefix="$1"
  local script_dir="$2"
  local results_root="${RESULTS_ROOT:-${script_dir}/results}"

  if [[ "${AE_REUSE_RESULTS_DIR:-0}" == "1" && -n "${RESULTS_DIR:-}" ]]; then
    RUN_ID="${RUN_ID:-$(ae_utc_timestamp)}"
  else
    RUN_ID="$(ae_utc_timestamp)"
    RESULTS_DIR="${results_root}/${prefix}_${RUN_ID}"
  fi

  mkdir -p "${RESULTS_DIR}"
  RESULTS_DIR="$(cd "${RESULTS_DIR}" && pwd)"
  results_root="$(cd "${results_root}" && pwd)"
  printf '%s\n' "${RESULTS_DIR}" > "${results_root}/current_${prefix}.txt"
  export RUN_ID
  export RESULTS_DIR
  export AE_RESULTS_ROOT="${results_root}"
  ae_start_resource_tracking
}

ae_start_resource_tracking() {
  # Alias scripts exec another runner using the same result directory. Keep the
  # original start and samples, but reinstall the EXIT trap after that exec.
  if [[ "${AE_RESOURCE_RESULTS_DIR:-}" != "${RESULTS_DIR}" ||
        -z "${AE_RESOURCE_START_NS:-}" || ! -d "${AE_RESOURCE_METRICS_DIR:-}" ]]; then
    AE_RESOURCE_START_NS="$(python3 -c 'import time; print(time.monotonic_ns())')"
    AE_RESOURCE_METRICS_DIR="$(mktemp -d "${RESULTS_DIR}/resource_usage.XXXXXX")"
    AE_RESOURCE_RESULTS_DIR="${RESULTS_DIR}"
  fi
  AE_RESOURCE_SUMMARY_HELPER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/resource_summary.py"
  export AE_RESOURCE_START_NS AE_RESOURCE_METRICS_DIR AE_RESOURCE_RESULTS_DIR AE_RESOURCE_SUMMARY_HELPER
  trap 'ae_finish_resource_tracking "$?"' EXIT
}

ae_finish_resource_tracking() {
  local rc="$1"
  trap - EXIT
  if ! python3 "${AE_RESOURCE_SUMMARY_HELPER}" \
    --start-ns "${AE_RESOURCE_START_NS}" \
    --results-dir "${RESULTS_DIR}" \
    --metrics-dir "${AE_RESOURCE_METRICS_DIR}" \
    --exit-code "${rc}"; then
    echo "[warning] Could not write the experiment resource summary" >&2
  fi
  exit "${rc}"
}

ae_start_run_log() {
  local prefix="$1"

  if [[ "${AE_LOG_ACTIVE:-0}" == "1" && -n "${RUN_LOG:-}" ]]; then
    return 0
  fi

  RUN_LOG="${RESULTS_DIR}/${prefix}_${RUN_ID}.log"
  printf '%s\n' "${RUN_LOG}" > "${AE_RESULTS_ROOT}/current_${prefix}_log.txt"
  export RUN_LOG
  export AE_LOG_ACTIVE=1
  exec > >(tee -a "${RUN_LOG}") 2>&1
}

ae_print_run_header() {
  if [[ "${AE_RUN_HEADER_PRINTED:-0}" == "1" ]]; then
    return 0
  fi

  export AE_RUN_HEADER_PRINTED=1
  echo "run_id=${RUN_ID}"
  echo "results_dir=${RESULTS_DIR}"
  if [[ -n "${RUN_LOG:-}" ]]; then
    echo "run_log=${RUN_LOG}"
  fi
}

ae_child_pgid=""

ae_terminate_child_group() {
  local signal_name="${1:-TERM}"
  if [[ -n "${ae_child_pgid}" ]]; then
    kill "-${signal_name}" -- "-${ae_child_pgid}" 2>/dev/null || true
  fi
}

ae_signal_handler() {
  ae_terminate_child_group TERM
  sleep "${AE_STOP_GRACE_SECONDS:-5}"
  ae_terminate_child_group KILL
  exit 143
}

ae_install_signal_traps() {
  trap ae_signal_handler TERM INT
}

ae_run() {
  if [[ ! -x /usr/bin/time ]]; then
    echo "[error] GNU time is required; run bash scripts/install_ubuntu_deps.sh" >&2
    return 127
  fi
  local metrics_file rc=0
  metrics_file="$(mktemp "${AE_RESOURCE_METRICS_DIR}/command.XXXXXX")"
  setsid /usr/bin/time -f 'elapsed_s=%e\nmax_rss_kib=%M\nexit_code=%x' \
    -o "${metrics_file}" -- "$@" &
  ae_child_pgid="$!"
  wait "${ae_child_pgid}" || rc="$?"
  ae_child_pgid=""
  return "${rc}"
}
