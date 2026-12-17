import { useCallback, useEffect, useLayoutEffect, useRef } from "react";
import { createPollingScope, runScopedSerialTask, type PollingContext } from "./pollingScope";
import { logWarn } from "./logger";
import { useWorkspaceVisible } from "./WorkspaceVisibility";

type SerialPollingOptions = {
  enabled?: boolean;
  immediate?: boolean;
  onError?: (error: unknown) => void;
  restartKey?: string | number | boolean | null;
};

export type SerialPollingController = {
  runNow: () => Promise<void>;
  waitForIdle: () => Promise<void>;
};

const MIN_POLL_INTERVAL_MS = 50;

/**
 * Run asynchronous polling through one shared in-flight task.
 *
 * Effect restarts, StrictMode replays, timer ticks and explicit refreshes all
 * reuse the same promise. A restart waits for previous work to settle before
 * running the latest task, so old and new query scopes cannot overlap.
 */
export function useSerialPolling(
  task: (context: PollingContext) => Promise<void>,
  intervalMs: number,
  options: SerialPollingOptions = {},
): SerialPollingController {
  const taskRef = useRef(task);
  const errorRef = useRef(options.onError);
  const inFlightRef = useRef<Promise<void> | null>(null);
  const scopeRef = useRef(createPollingScope());
  taskRef.current = task;
  errorRef.current = options.onError;

  const visible = useWorkspaceVisible();
  const enabled = visible && (options.enabled ?? true);
  const immediate = options.immediate ?? true;
  const restartKey = options.restartKey ?? null;
  const safeIntervalMs = Math.max(MIN_POLL_INTERVAL_MS, intervalMs);

  // Retire the committed scope before paint on key changes, disable or unmount.
  // A new disabled scope still permits explicit refresh after a mutation.
  useLayoutEffect(() => {
    const scope = createPollingScope();
    scopeRef.current = scope;
    return () => scope.retire();
  }, [enabled, restartKey]);

  const waitForIdle = useCallback(async () => {
    const active = inFlightRef.current;
    if (active) await active;
  }, []);

  const runNow = useCallback((): Promise<void> => {
    return runScopedSerialTask(inFlightRef, scopeRef.current, taskRef.current, (error) => {
      try {
        if (errorRef.current) errorRef.current(error);
        else logWarn("polling", "Serial poll failed", { error });
      } catch (handlerError) {
        logWarn("polling", "Serial poll error handler failed", { error: handlerError });
      }
    });
  }, []);

  useEffect(() => {
    if (!enabled) return undefined;

    let cancelled = false;
    let timerId: number | undefined;

    const schedule = () => {
      if (!cancelled) {
        timerId = window.setTimeout(() => void runScheduled(), safeIntervalMs);
      }
    };

    async function runScheduled() {
      await runNow();
      schedule();
    }

    async function runImmediateLatest() {
      await waitForIdle();
      if (cancelled) return;
      await runNow();
      schedule();
    }

    if (immediate) void runImmediateLatest();
    else schedule();

    return () => {
      cancelled = true;
      if (timerId !== undefined) window.clearTimeout(timerId);
    };
  }, [enabled, immediate, restartKey, runNow, safeIntervalMs, waitForIdle]);

  return { runNow, waitForIdle };
}
