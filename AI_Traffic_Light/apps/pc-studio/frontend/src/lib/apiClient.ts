import { FrontendErrorCodes } from "./errorCodes";
import { logError, logInfo } from "./logger";

export type ApiEnvelope<T> = {
  ok: boolean;
  data?: T;
  error?: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
  meta?: {
    request_id?: string;
    [key: string]: unknown;
  };
};

function isApiEnvelope<T>(value: unknown): value is ApiEnvelope<T> {
  return Boolean(value && typeof value === "object" && "ok" in value);
}

export class ApiRequestError extends Error {
  code?: string;
  requestId?: string;

  constructor(message: string, code?: string, requestId?: string) {
    super(message);
    this.name = "ApiRequestError";
    this.code = code;
    this.requestId = requestId;
  }
}

export function isRequestCancelled(error: unknown, signal?: AbortSignal | null): boolean {
  return Boolean(signal?.aborted) || (error instanceof Error && error.name === "AbortError");
}

export async function requestJsonStrict<T>(endpoint: string, options?: RequestInit): Promise<T> {
  try {
    options?.signal?.throwIfAborted();
    const res = await fetch(endpoint, options);
    let payload: unknown;
    try {
      payload = await res.json();
    } catch (error) {
      if (isRequestCancelled(error, options?.signal)) throw error;
      throw new ApiRequestError(`API returned HTTP ${res.status} without a JSON response.`);
    }
    options?.signal?.throwIfAborted();

    if (isApiEnvelope<T>(payload)) {
      if (res.ok && payload.ok && payload.data !== undefined) {
        logInfo("api", "API envelope response received", {
          endpoint,
          request_id: payload.meta?.request_id,
        });
        return payload.data;
      }

      throw new ApiRequestError(
        payload.error?.message ?? `API request failed with HTTP ${res.status}.`,
        payload.error?.code,
        payload.meta?.request_id,
      );
    }

    if (!res.ok) {
      throw new ApiRequestError(`API request failed with HTTP ${res.status}.`);
    }

    logInfo("api", "Legacy raw API response received", { endpoint });
    return payload as T;
  } catch (error) {
    if (!isRequestCancelled(error, options?.signal)) {
      logError("api", FrontendErrorCodes.API_FETCH_FAILED, error, { endpoint });
    }
    throw error;
  }
}

export async function requestJson<T>(
  endpoint: string,
  fallback: T,
  options?: RequestInit,
): Promise<T> {
  try {
    return await requestJsonStrict<T>(endpoint, options);
  } catch (error) {
    if (isRequestCancelled(error, options?.signal)) throw error;
    return fallback;
  }
}

/** Binary exports retain the same envelope errors, request IDs and abort contract. */
export async function requestBlobStrict(endpoint: string, options?: RequestInit, expectedType = "application/zip"): Promise<Blob> {
  try {
    options?.signal?.throwIfAborted();
    const response = await fetch(endpoint, options);
    const requestId = response.headers.get("X-Request-ID") ?? undefined;
    const mediaType = response.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase();
    if (!response.ok || mediaType !== expectedType) {
      let payload: unknown;
      try { payload = await response.json(); }
      catch (error) { if (isRequestCancelled(error, options?.signal)) throw error; }
      options?.signal?.throwIfAborted();
      if (isApiEnvelope<never>(payload)) throw new ApiRequestError(payload.error?.message ?? `Expected ${expectedType}; API returned HTTP ${response.status}.`, payload.error?.code, payload.meta?.request_id ?? requestId);
      throw new ApiRequestError(`Expected ${expectedType}; API returned HTTP ${response.status}.`, undefined, requestId);
    }
    const blob = await response.blob();
    options?.signal?.throwIfAborted();
    logInfo("api", "Binary API export received", { endpoint, request_id: requestId });
    return blob;
  } catch (error) {
    if (!isRequestCancelled(error, options?.signal)) logError("api", FrontendErrorCodes.API_FETCH_FAILED, error, { endpoint });
    throw error;
  }
}
