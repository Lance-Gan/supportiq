import { useState } from "react"

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"

import { Clipboard, RefreshCw } from "lucide-react"

import { useParams } from "react-router"

import { getErrorMessage } from "../api/client"

import { ticketKeys } from "../api/queryKeys"

import { toast } from "sonner"

import {
  getSavedAnalysis,
  getSimilarTickets,
  getTicket,
  runFullAnalysis,
  updateTicketStatus,
} from "../api/tickets"

import { RetrievalScores } from "../components/analysis/RetrievalScores"

import { PageHeader } from "../components/layout/PageHeader"

import { Badge } from "../components/ui/Badge"

import { Button } from "../components/ui/Button"

import { Card } from "../components/ui/Card"

import { ErrorState } from "../components/ui/ErrorState"

import { LoadingState } from "../components/ui/LoadingState"

import type { TicketStatus } from "../types/ticket"

import { formatDateTime, formatPercent } from "../utils/format"

import { SimilarTicketsCard } from "../components/analysis/SimilarTicketsCard"

export function TicketDetailPage() {
  const params = useParams()
  const queryClient = useQueryClient()

  const [copied, setCopied] = useState(false)

  const ticketId = Number(params.ticketId)

  const validTicketId = Number.isInteger(ticketId) && ticketId > 0

  const ticketQuery = useQuery({
    queryKey: ticketKeys.detail(ticketId),
    queryFn: () => getTicket(ticketId),
    enabled: validTicketId,
  })

  const analysisQuery = useQuery({
    queryKey: ticketKeys.analysis(ticketId),
    queryFn: () => getSavedAnalysis(ticketId),
    enabled: validTicketId,
    retry: false,
  })

  const similarTicketsQuery = useQuery({
    queryKey: ticketKeys.similar(ticketId),

    queryFn: () => getSimilarTickets(ticketId),

    enabled: Number.isInteger(ticketId),
  })

  const statusMutation = useMutation({
    mutationFn: updateTicketStatus,

    onSuccess: async (updatedTicket) => {
      toast.success("Ticket status updated")

      queryClient.setQueryData(
        ticketKeys.detail(updatedTicket.id),
        updatedTicket,
      )

      await queryClient.invalidateQueries({
        queryKey: ticketKeys.lists(),
      })
    },

    onError: (error) => {
      toast.error(getErrorMessage(error))
    },
  })

  const analysisMutation = useMutation({
    mutationFn: () => runFullAnalysis(ticketId),

    onSuccess: async (analysis) => {
      toast.success("Full analysis completed")

      queryClient.setQueryData(ticketKeys.analysis(ticketId), analysis)

      await queryClient.invalidateQueries({
        queryKey: ticketKeys.detail(ticketId),
      })
    },

    onError: (error) => {
      toast.error(getErrorMessage(error))
    },
  })

  if (!validTicketId) {
    return <ErrorState message="The ticket ID is invalid." />
  }

  if (ticketQuery.isPending) {
    return <LoadingState message="Loading ticket..." />
  }

  if (ticketQuery.isError) {
    return (
      <ErrorState
        message={getErrorMessage(ticketQuery.error)}
        onRetry={() => void ticketQuery.refetch()}
      />
    )
  }

  const ticket = ticketQuery.data

  const analysis = analysisMutation.data ?? analysisQuery.data

  async function copyReply() {
    if (!analysis) {
      return
    }

    await navigator.clipboard.writeText(analysis.suggested_reply)

    setCopied(true)

    window.setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Ticket #${ticket.id}`}
        description={ticket.title}
        backTo="/tickets"
        backLabel="Back to tickets"
        actions={
          <Button
            disabled={analysisMutation.isPending}
            onClick={() => analysisMutation.mutate()}
          >
            <RefreshCw
              className={
                analysisMutation.isPending ? "h-4 w-4 animate-spin" : "h-4 w-4"
              }
              aria-hidden="true"
            />

            {analysisMutation.isPending ? "Analysing..." : "Run Full Analysis"}
          </Button>
        }
      />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
        <Card className="p-6 xl:col-span-2">
          <h2 className="text-lg font-semibold">Customer issue</h2>

          <p className="mt-4 leading-7 whitespace-pre-wrap text-slate-700">
            {ticket.description}
          </p>

          <dl className="mt-6 grid grid-cols-1 gap-5 border-t border-slate-200 pt-6 sm:grid-cols-2">
            <div>
              <dt className="text-sm text-slate-500">Category</dt>
              <dd className="mt-2">
                <Badge value={ticket.category} />
              </dd>
            </div>

            <div>
              <dt className="text-sm text-slate-500">Priority</dt>
              <dd className="mt-2">
                <Badge value={ticket.priority} type="priority" />
              </dd>
            </div>

            <div>
              <dt className="text-sm text-slate-500">Category confidence</dt>
              <dd className="mt-1 font-semibold">
                {formatPercent(ticket.category_confidence)}
              </dd>
            </div>

            <div>
              <dt className="text-sm text-slate-500">Priority score</dt>
              <dd className="mt-1 font-semibold">
                {ticket.priority_score ?? "Not available"}
              </dd>
            </div>

            <div>
              <dt className="text-sm text-slate-500">Created</dt>
              <dd className="mt-1 text-sm">
                {formatDateTime(ticket.created_at)}
              </dd>
            </div>

            <div>
              <dt className="text-sm text-slate-500">Last analysed</dt>
              <dd className="mt-1 text-sm">
                {formatDateTime(ticket.analyzed_at)}
              </dd>
            </div>
          </dl>
        </Card>

        <Card className="p-6">
          <h2 className="text-lg font-semibold">Workflow</h2>

          <label
            htmlFor="ticket-status"
            className="mt-4 block text-sm font-medium text-slate-600"
          >
            Status
          </label>

          <select
            id="ticket-status"
            value={ticket.status}
            disabled={statusMutation.isPending}
            onChange={(event) =>
              statusMutation.mutate({
                ticketId: ticket.id,
                status: event.target.value as TicketStatus,
              })
            }
            className="focus:border-brand-500 focus:ring-brand-100 mt-2 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 outline-none focus:ring-2"
          >
            <option value="open">Open</option>
            <option value="in_progress">In progress</option>
            <option value="resolved">Resolved</option>
            <option value="closed">Closed</option>
          </select>

          <div className="mt-4">
            <Badge value={ticket.status} type="status" />
          </div>

          {statusMutation.isError && (
            <p className="mt-4 text-sm text-red-600">
              {getErrorMessage(statusMutation.error)}
            </p>
          )}
        </Card>
      </div>

      {analysisMutation.isError && (
        <ErrorState message={getErrorMessage(analysisMutation.error)} />
      )}

      {analysisQuery.isPending && (
        <LoadingState message="Checking for saved analysis..." />
      )}

      {!analysisQuery.isPending && !analysis && (
        <Card className="p-6">
          <h2 className="font-semibold">No full analysis yet</h2>

          <p className="mt-2 text-sm text-slate-500">
            Run the full analysis to retrieve knowledge articles, detect missing
            information and generate a suggested reply.
          </p>
        </Card>
      )}

      {analysis && (
        <>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <Card className="p-6">
              <p className="text-sm text-slate-500">Predicted category</p>

              <p className="mt-2 text-xl font-bold">{analysis.category}</p>

              <p className="mt-2 text-sm text-slate-500">
                Confidence: {formatPercent(analysis.category_confidence)}
              </p>
            </Card>

            <Card className="p-6">
              <p className="text-sm text-slate-500">Predicted priority</p>

              <div className="mt-3">
                <Badge value={analysis.priority} type="priority" />
              </div>

              <p className="mt-3 text-sm text-slate-500">
                Score: {analysis.priority_score}
              </p>
            </Card>

            <Card className="p-6">
              <p className="text-sm text-slate-500">Information completeness</p>

              <p className="mt-2 text-xl font-bold">
                {formatPercent(analysis.completeness_score)}
              </p>

              <p className="mt-2 text-sm text-slate-500">
                {analysis.retrieved_article_count} related articles
              </p>
            </Card>
          </div>

          <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
            <Card className="p-6">
              <h2 className="text-lg font-semibold">Missing information</h2>

              {analysis.missing_information.length === 0 ? (
                <p className="mt-4 text-sm text-emerald-700">
                  No required information appears to be missing.
                </p>
              ) : (
                <ul className="mt-4 list-disc space-y-2 pl-5 text-sm text-slate-700">
                  {analysis.missing_information.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              )}
            </Card>

            <Card className="p-6">
              <h2 className="text-lg font-semibold">Related articles</h2>

              {analysis.related_articles.length === 0 ? (
                <p className="mt-4 text-sm text-slate-500">
                  No sufficiently relevant knowledge article was found.
                </p>
              ) : (
                <div className="mt-4 space-y-4">
                  {analysis.related_articles.map((article) => (
                    <div
                      key={article.article_id}
                      className="rounded-lg border border-slate-200 p-4"
                    >
                      <div className="flex justify-between gap-4">
                        <h3 className="font-semibold">{article.title}</h3>

                        <span className="text-xs text-slate-500">
                          {formatPercent(article.similarity_score)}
                        </span>
                      </div>

                      <p className="mt-2 text-sm text-slate-600">
                        {article.summary}
                      </p>

                      <RetrievalScores
                        keywordScore={article.keyword_score}
                        semanticScore={article.semantic_score}
                        hybridScore={article.hybrid_score}
                      />
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>

          <Card className="p-6">
            <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <h2 className="text-lg font-semibold">Suggested reply</h2>

                <p className="mt-1 text-sm text-slate-500">
                  Review this draft before sending it to a customer.
                </p>
              </div>

              <Button variant="secondary" onClick={() => void copyReply()}>
                <Clipboard className="h-4 w-4" aria-hidden="true" />

                {copied ? "Copied" : "Copy reply"}
              </Button>
            </div>

            <pre className="mt-5 overflow-x-auto rounded-lg bg-slate-950 p-5 font-sans text-sm leading-7 whitespace-pre-wrap text-slate-100">
              {analysis.suggested_reply}
            </pre>

            <div className="mt-4 space-y-1">
              <p className="text-xs text-slate-500">
                Retrieval: {analysis.retrieval_method}
              </p>

              <p className="text-xs text-slate-500">
                Version: {analysis.analysis_version}
              </p>

              <p className="text-xs text-slate-500">
                Analysed: {formatDateTime(analysis.analyzed_at)}
              </p>
            </div>
          </Card>
        </>
      )}

      {similarTicketsQuery.data && (
        <SimilarTicketsCard tickets={similarTicketsQuery.data.items} />
      )}
    </div>
  )
}
