import axios, { type AxiosError } from "axios"

import type { ApiErrorResponse } from "../types/api"

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL

if (!apiBaseUrl) {
  throw new Error("VITE_API_BASE_URL is not configured")
}

export class ApiError extends Error {
  readonly status: number | undefined
  readonly code: string
  readonly requestId: string | undefined
  readonly details: unknown

  constructor(options: {
    message: string
    status?: number
    code?: string
    requestId?: string
    details?: unknown
  }) {
    super(options.message)

    this.name = "ApiError"
    this.status = options.status
    this.code = options.code ?? "unknown_error"
    this.requestId = options.requestId
    this.details = options.details
  }
}

export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  timeout: 10_000,
  headers: {
    Accept: "application/json",
  },
})

apiClient.interceptors.request.use((config) => {
  config.headers.set("X-Request-ID", crypto.randomUUID())

  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorResponse>) => {
    const apiError = error.response?.data?.error

    return Promise.reject(
      new ApiError({
        message: apiError?.message ?? error.message ?? "The request failed",
        status: error.response?.status,
        code: apiError?.code ?? "network_error",
        requestId:
          apiError?.request_id ?? error.response?.headers["x-request-id"],
        details: apiError?.details,
      }),
    )
  },
)

export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.requestId
      ? `${error.message} (Request ID: ${error.requestId})`
      : error.message
  }

  if (error instanceof Error) {
    return error.message
  }

  return "An unexpected error occurred"
}
