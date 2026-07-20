import { useQuery } from "@tanstack/react-query"

import { FileText } from "lucide-react"

import { getErrorMessage } from "../api/client"

import { knowledgeKeys } from "../api/queryKeys"

import { listKnowledgeArticles } from "../api/knowledge"

import { PageHeader } from "../components/layout/PageHeader"

import { Badge } from "../components/ui/Badge"

import { Card } from "../components/ui/Card"

import { EmptyState } from "../components/ui/EmptyState"

import { ErrorState } from "../components/ui/ErrorState"

import { LoadingState } from "../components/ui/LoadingState"

export function KnowledgeBasePage() {
  const knowledgeQuery = useQuery({
    queryKey: knowledgeKeys.list(),

    queryFn: listKnowledgeArticles,
  })

  if (knowledgeQuery.isPending) {
    return <LoadingState message="Loading knowledge base..." />
  }

  if (knowledgeQuery.isError) {
    return (
      <ErrorState
        message={getErrorMessage(knowledgeQuery.error)}
        onRetry={() => void knowledgeQuery.refetch()}
      />
    )
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Knowledge Base"
        description="Articles used by the TF-IDF retrieval pipeline."
      />

      {knowledgeQuery.data.length === 0 ? (
        <EmptyState
          title="Knowledge base is empty"
          description="Run the backend knowledge seed script before performing full analysis."
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
          {knowledgeQuery.data.map((article) => (
            <Card key={article.id} className="p-6">
              <div className="flex items-start gap-4">
                <div className="bg-brand-50 text-brand-700 rounded-lg p-3">
                  <FileText className="h-5 w-5" aria-hidden="true" />
                </div>

                <div className="min-w-0 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <h2 className="font-semibold text-slate-950">
                      {article.title}
                    </h2>

                    <Badge value={article.category} />
                  </div>

                  <p className="mt-3 text-sm leading-6 text-slate-600">
                    {article.summary}
                  </p>

                  <p className="mt-3 text-xs text-slate-400">
                    Source: {article.source_file}
                  </p>

                  <details className="mt-4">
                    <summary className="text-brand-700 cursor-pointer text-sm font-semibold">
                      View article content
                    </summary>
                  </details>
                </div>
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
