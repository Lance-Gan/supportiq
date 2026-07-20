import { LoaderCircle } from "lucide-react"

export function LoadingState({
  message = "Loading data...",
}: {
  message?: string
}) {
  return (
    <div className="flex min-h-48 items-center justify-center gap-3 text-slate-500">
      <LoaderCircle className="h-5 w-5 animate-spin" aria-hidden="true" />

      <span>{message}</span>
    </div>
  )
}
