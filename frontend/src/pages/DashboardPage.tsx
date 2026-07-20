import { useMemo } from "react"

import { useQuery } from "@tanstack/react-query"

import { AlertTriangle, CheckCircle2, Clock3, Tickets } from "lucide-react"

import { listTickets } from "../api/tickets"

import { ticketKeys } from "../api/queryKeys"

import { PageHeader } from "../components/layout/PageHeader"

import { Card } from "../components/ui/Card"

import { ErrorState } from "../components/ui/ErrorState"

import { LoadingState } from "../components/ui/LoadingState"

import { getErrorMessage } from "../api/client"

const params = {
  page: 1,
  page_size: 100,
  sort_by: "created_at" as const,
  sort_order: "desc" as const,
}

export function DashboardPage() {
  const ticketsQuery = useQuery({
    queryKey: ticketKeys.list(params),
    queryFn: () => listTickets(params),
  })

  const dashboard = useMemo(() => {
    const tickets = ticketsQuery.data?.items ?? []

    const categoryCounts = tickets.reduce<Record<string, number>>(
      (counts, ticket) => {
        const category = ticket.category ?? "Unclassified"

        counts[category] = (counts[category] ?? 0) + 1

        return counts
      },
      {},
    )

    const categories = Object.entries(categoryCounts).sort(
      ([, first], [, second]) => second - first,
    )

    return {
      total: ticketsQuery.data?.total ?? 0,

      open: tickets.filter((ticket) => ticket.status === "open").length,

      highPriority: tickets.filter(
        (ticket) => ticket.priority === "high" || ticket.priority === "urgent",
      ).length,

      resolved: tickets.filter(
        (ticket) => ticket.status === "resolved" || ticket.status === "closed",
      ).length,

      categories,
      sampledTickets: tickets.length,
    }
  }, [ticketsQuery.data])

  if (ticketsQuery.isPending) {
    return <LoadingState message="Loading dashboard..." />
  }

  if (ticketsQuery.isError) {
    return (
      <ErrorState
        message={getErrorMessage(ticketsQuery.error)}
        onRetry={() => void ticketsQuery.refetch()}
      />
    )
  }

  const metrics = [
    {
      title: "Total Tickets",
      value: dashboard.total,
      icon: Tickets,
      style: "bg-blue-50 text-blue-700",
    },
    {
      title: "Open Tickets",
      value: dashboard.open,
      icon: Clock3,
      style: "bg-amber-50 text-amber-700",
    },
    {
      title: "High Priority",
      value: dashboard.highPriority,
      icon: AlertTriangle,
      style: "bg-red-50 text-red-700",
    },
    {
      title: "Resolved",
      value: dashboard.resolved,
      icon: CheckCircle2,
      style: "bg-emerald-50 text-emerald-700",
    },
  ]

  const highestCategoryCount = dashboard.categories[0]?.[1] ?? 1

  return (
    <div className="space-y-8">
      <PageHeader
        title="Dashboard"
        description="Overview of support ticket activity and AI classification."
      />

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => {
          const Icon = metric.icon

          return (
            <Card key={metric.title} className="p-5">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium text-slate-500">
                    {metric.title}
                  </p>

                  <p className="mt-2 text-3xl font-bold text-slate-950">
                    {metric.value}
                  </p>
                </div>

                <div className={`rounded-xl p-3 ${metric.style}`}>
                  <Icon className="h-6 w-6" aria-hidden="true" />
                </div>
              </div>
            </Card>
          )
        })}
      </section>

      <Card className="p-6">
        <div>
          <h2 className="text-lg font-semibold text-slate-950">
            Category distribution
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Based on the first {dashboard.sampledTickets} tickets.
          </p>
        </div>

        <div className="mt-6 space-y-4">
          {dashboard.categories.map(([category, count]) => {
            const width = (count / highestCategoryCount) * 100

            return (
              <div key={category}>
                <div className="mb-1 flex justify-between text-sm">
                  <span className="font-medium text-slate-700">{category}</span>

                  <span className="text-slate-500">{count}</span>
                </div>

                <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                  <div
                    className="bg-brand-600 h-full rounded-full"
                    style={{
                      width: `${width}%`,
                    }}
                  />
                </div>
              </div>
            )
          })}
        </div>
      </Card>
    </div>
  )
}
