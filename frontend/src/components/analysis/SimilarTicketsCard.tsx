import { History } from "lucide-react"

import { Link } from "react-router"

import type { SimilarTicket } from "../../types/analysis"

import { Badge } from "../ui/Badge"
import { Card } from "../ui/Card"

interface SimilarTicketsCardProps {
  tickets: SimilarTicket[]
}

export function SimilarTicketsCard({ tickets }: SimilarTicketsCardProps) {
  return (
    <Card className="p-6">
      <div className="flex items-center gap-3">
        <div className="bg-brand-50 text-brand-700 rounded-lg p-2.5">
          <History className="h-5 w-5" aria-hidden="true" />
        </div>

        <div>
          <h2 className="font-semibold text-slate-950">
            Similar resolved tickets
          </h2>

          <p className="mt-1 text-sm text-slate-500">
            Historical cases retrieved using semantic similarity.
          </p>
        </div>
      </div>

      {tickets.length === 0 ? (
        <p className="mt-6 text-sm text-slate-500">
          No similar resolved tickets were found.
        </p>
      ) : (
        <div className="mt-6 divide-y divide-slate-200">
          {tickets.map((ticket) => (
            <Link
              key={ticket.ticket_id}
              to={`/tickets/${ticket.ticket_id}`}
              className="hover:text-brand-700 block py-4 transition first:pt-0 last:pb-0"
            >
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="font-semibold">
                    #{ticket.ticket_id} {ticket.title}
                  </p>

                  <div className="mt-2 flex flex-wrap gap-2">
                    <Badge value={ticket.status} type="status" />

                    <Badge value={ticket.priority} type="priority" />

                    <Badge value={ticket.category} />
                  </div>
                </div>

                <span className="text-sm font-semibold text-slate-600">
                  {Math.round(ticket.similarity_score * 100)}%
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </Card>
  )
}
