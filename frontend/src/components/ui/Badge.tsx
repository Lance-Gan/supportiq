import { cn } from "../../utils/cn"
import { formatLabel } from "../../utils/format"

interface BadgeProps {
  value: string | null
  type?: "status" | "priority" | "category"
}

const statusStyles: Record<string, string> = {
  open: "bg-blue-50 text-blue-700 ring-blue-600/20",
  in_progress: "bg-amber-50 text-amber-700 ring-amber-600/20",
  resolved: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  closed: "bg-slate-100 text-slate-700 ring-slate-600/20",
}

const priorityStyles: Record<string, string> = {
  low: "bg-slate-100 text-slate-700 ring-slate-600/20",
  medium: "bg-blue-50 text-blue-700 ring-blue-600/20",
  high: "bg-orange-50 text-orange-700 ring-orange-600/20",
  urgent: "bg-red-50 text-red-700 ring-red-600/20",
}

export function Badge({ value, type = "category" }: BadgeProps) {
  if (!value) {
    return <span className="text-sm text-slate-400">Not available</span>
  }

  const style =
    type === "status"
      ? statusStyles[value]
      : type === "priority"
        ? priorityStyles[value]
        : "bg-violet-50 text-violet-700 ring-violet-600/20"

  return (
    <span
      className={cn(
        "inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset",
        style,
      )}
    >
      {formatLabel(value)}
    </span>
  )
}
