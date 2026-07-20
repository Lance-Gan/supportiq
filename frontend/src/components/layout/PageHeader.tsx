import type { ReactNode } from "react"

import { ArrowLeft } from "lucide-react"
import { Link } from "react-router"

interface PageHeaderProps {
  title: string
  description?: string
  actions?: ReactNode

  backTo?: string
  backLabel?: string
}

export function PageHeader({
  title,
  description,
  actions,
  backTo,
  backLabel = "Back",
}: PageHeaderProps) {
  return (
    <div className="space-y-4">
      {backTo && (
        <Link
          to={backTo}
          className="inline-flex items-center gap-2 rounded-lg text-sm font-semibold text-slate-600 transition hover:text-brand-700 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 focus-visible:ring-offset-2"
        >
          <ArrowLeft
            className="h-4 w-4"
            aria-hidden="true"
          />

          {backLabel}
        </Link>
      )}

      <div className="flex flex-col gap-4 border-b border-slate-200 pb-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-950">
            {title}
          </h1>

          {description && (
            <p className="mt-1 text-sm text-slate-500">
              {description}
            </p>
          )}
        </div>

        {actions && (
          <div className="flex items-center gap-3">
            {actions}
          </div>
        )}
      </div>
    </div>
  )
}