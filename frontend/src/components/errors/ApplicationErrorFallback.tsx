import type {
  FallbackProps,
} from "react-error-boundary"

import {
  CircleAlert,
} from "lucide-react"

import {
  Button,
} from "../ui/Button"

export function ApplicationErrorFallback({
  error,
  resetErrorBoundary,
}: FallbackProps) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 p-6">
      <div className="w-full max-w-lg rounded-2xl border border-red-200 bg-white p-8 text-center shadow-lg">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-red-50 text-red-700">
          <CircleAlert
            className="h-6 w-6"
            aria-hidden="true"
          />
        </div>

        <h1 className="mt-5 text-xl font-bold text-slate-950">
          SupportIQ could not display this page
        </h1>

        <p className="mt-3 text-sm leading-6 text-slate-600">
          An unexpected frontend error occurred.
          Your backend data has not been deleted.
        </p>

        <pre className="mt-5 max-h-40 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-950 p-4 text-left text-xs text-slate-100">
          {error instanceof Error ? error.message: "An unknown error occurred"}
        </pre>

        <div className="mt-6 flex justify-center">
          <Button
            onClick={
              resetErrorBoundary
            }
          >
            Reload application
          </Button>
        </div>
      </div>
    </main>
  )
}