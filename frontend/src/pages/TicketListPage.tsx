import { useDeferredValue, useState } from "react"

import { useQuery } from "@tanstack/react-query"

import { Link } from "react-router"

import { Plus, Search } from "lucide-react"

import { getErrorMessage } from "../api/client"

import { ticketKeys } from "../api/queryKeys"

import { listTickets } from "../api/tickets"

import { PageHeader } from "../components/layout/PageHeader"

import { Badge } from "../components/ui/Badge"

import { Button } from "../components/ui/Button"

import { Card } from "../components/ui/Card"

import { EmptyState } from "../components/ui/EmptyState"

import { ErrorState } from "../components/ui/ErrorState"

import { LoadingState } from "../components/ui/LoadingState"

import type { TicketPriority, TicketStatus } from "../types/ticket"

import { formatDateTime } from "../utils/format"

const categories = [
  "",
  "Account",
  "Billing",
  "Subscription",
  "Bug Report",
  "Technical Issue",
  "Feature Request",
  "Security",
  "General Question",
]

export function TicketListPage() {
  const [page, setPage] = useState(1)

  const [search, setSearch] = useState("")

  const [status, setStatus] = useState<TicketStatus | "">("")

  const [priority, setPriority] = useState<TicketPriority | "">("")

  const [category, setCategory] = useState("")

  const deferredSearch = useDeferredValue(search.trim())

  const params = {
    page,
    page_size: 10,
    search: deferredSearch || undefined,
    status: status || undefined,
    priority: priority || undefined,
    category: category || undefined,
    sort_by: "created_at" as const,
    sort_order: "desc" as const,
  }

  const ticketsQuery = useQuery({
    queryKey: ticketKeys.list(params),
    queryFn: () => listTickets(params),
  })

  function resetPage() {
    setPage(1)
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Tickets"
        description="Search, filter and review customer support tickets."
        actions={
          <Link to="/tickets/new">
            <Button>
              <Plus className="h-4 w-4" aria-hidden="true" />
              Create Ticket
            </Button>
          </Link>
        }
      />

      <Card className="p-4">
        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-5">
          <label className="relative xl:col-span-2">
            <span className="sr-only">Search tickets</span>

            <Search
              className="pointer-events-none absolute top-2.5 left-3 h-5 w-5 text-slate-400"
              aria-hidden="true"
            />

            <input
              value={search}
              onChange={(event) => {
                setSearch(event.target.value)
                resetPage()
              }}
              placeholder="Search title or description"
              className="focus:border-brand-500 focus:ring-brand-100 w-full rounded-lg border border-slate-300 bg-white py-2 pr-3 pl-10 text-sm transition outline-none focus:ring-2"
            />
          </label>

          <select
            value={status}
            onChange={(event) => {
              setStatus(event.target.value as TicketStatus | "")
              resetPage()
            }}
            className="focus:border-brand-500 focus:ring-brand-100 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:ring-2"
          >
            <option value="">All statuses</option>
            <option value="open">Open</option>
            <option value="in_progress">In progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>

          <select
            value={priority}
            onChange={(event) => {
              setPriority(event.target.value as TicketPriority | "")
              resetPage()
            }}
            className="focus:border-brand-500 focus:ring-brand-100 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:ring-2"
          >
            <option value="">All priorities</option>
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="urgent">Urgent</option>
          </select>

          <select
            value={category}
            onChange={(event) => {
              setCategory(event.target.value)
              resetPage()
            }}
            className="focus:border-brand-500 focus:ring-brand-100 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:ring-2"
          >
            {categories.map((categoryOption) => (
              <option key={categoryOption || "all"} value={categoryOption}>
                {categoryOption || "All categories"}
              </option>
            ))}
          </select>
        </div>
      </Card>

      {ticketsQuery.isPending && <LoadingState message="Loading tickets..." />}

      {ticketsQuery.isError && (
        <ErrorState
          message={getErrorMessage(ticketsQuery.error)}
          onRetry={() => void ticketsQuery.refetch()}
        />
      )}

      {ticketsQuery.data && ticketsQuery.data.items.length === 0 && (
        <EmptyState
          title="No tickets found"
          description="Create a ticket or change the current search filters."
        />
      )}

      {ticketsQuery.data && ticketsQuery.data.items.length > 0 && (
        <Card className="overflow-hidden">
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  {[
                    "ID",
                    "Title",
                    "Category",
                    "Priority",
                    "Status",
                    "Created",
                  ].map((heading) => (
                    <th
                      key={heading}
                      className="px-4 py-3 text-left text-xs font-semibold tracking-wide text-slate-500 uppercase"
                    >
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-100 bg-white">
                {ticketsQuery.data.items.map((ticket) => (
                  <tr key={ticket.id} className="hover:bg-slate-50">
                    <td className="px-4 py-4 text-sm whitespace-nowrap text-slate-500">
                      #{ticket.id}
                    </td>

                    <td className="min-w-72 px-4 py-4">
                      <Link
                        to={`/tickets/${ticket.id}`}
                        className="hover:text-brand-700 font-semibold text-slate-900"
                      >
                        {ticket.title}
                      </Link>

                      <p className="mt-1 line-clamp-1 text-sm text-slate-500">
                        {ticket.description}
                      </p>
                    </td>

                    <td className="px-4 py-4 whitespace-nowrap">
                      <Badge value={ticket.category} />
                    </td>

                    <td className="px-4 py-4 whitespace-nowrap">
                      <Badge value={ticket.priority} type="priority" />
                    </td>

                    <td className="px-4 py-4 whitespace-nowrap">
                      <Badge value={ticket.status} type="status" />
                    </td>

                    <td className="px-4 py-4 text-sm whitespace-nowrap text-slate-500">
                      {formatDateTime(ticket.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex flex-col gap-3 border-t border-slate-200 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-sm text-slate-500">
              Page {ticketsQuery.data.page} of{" "}
              {Math.max(ticketsQuery.data.pages, 1)}, {ticketsQuery.data.total}{" "}
              tickets
            </p>

            <div className="flex gap-2">
              <Button
                variant="secondary"
                disabled={page <= 1}
                onClick={() => setPage((value) => Math.max(value - 1, 1))}
              >
                Previous
              </Button>

              <Button
                variant="secondary"
                disabled={page >= ticketsQuery.data.pages}
                onClick={() => setPage((value) => value + 1)}
              >
                Next
              </Button>
            </div>
          </div>
        </Card>
      )}
    </div>
  )
}
