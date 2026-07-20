import { Inbox } from "lucide-react"

interface EmptyStateProps {
  title: string
  description: string
}

export function EmptyState({ title, description }: EmptyStateProps) {
  return (
    <div className="flex min-h-56 flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-white p-8 text-center">
      <div className="rounded-full bg-slate-100 p-3">
        <Inbox className="h-6 w-6 text-slate-500" aria-hidden="true" />
      </div>

      <h2 className="mt-4 font-semibold text-slate-900">{title}</h2>

      <p className="mt-2 max-w-md text-sm text-slate-500">{description}</p>
    </div>
  )
}
