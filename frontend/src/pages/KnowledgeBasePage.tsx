import { useState } from "react"

import { useQuery } from "@tanstack/react-query"

import {
  Eye,
  FileText,
} from "lucide-react"

import {
  getErrorMessage,
} from "../api/client"

import {
  listKnowledgeArticles,
} from "../api/knowledge"

import {
  knowledgeKeys,
} from "../api/queryKeys"

import {
  KnowledgeArticleDialog,
} from "../components/knowledge/KnowledgeArticleDialog"

import {
  PageHeader,
} from "../components/layout/PageHeader"

import { Badge } from "../components/ui/Badge"
import { Button } from "../components/ui/Button"
import { Card } from "../components/ui/Card"
import { EmptyState } from "../components/ui/EmptyState"
import { ErrorState } from "../components/ui/ErrorState"
import { LoadingState } from "../components/ui/LoadingState"

export function KnowledgeBasePage() {
  const [
    selectedArticleId,
    setSelectedArticleId,
  ] = useState<number | null>(
    null,
  )

  const knowledgeQuery = useQuery({
    queryKey:
      knowledgeKeys.list(),

    queryFn:
      listKnowledgeArticles,
  })

  if (knowledgeQuery.isPending) {
    return (
      <LoadingState message="Loading knowledge base..." />
    )
  }

  if (knowledgeQuery.isError) {
    return (
      <ErrorState
        message={getErrorMessage(
          knowledgeQuery.error,
        )}
        onRetry={() =>
          void knowledgeQuery.refetch()
        }
      />
    )
  }

  return (
    <div className="space-y-6">
      <PageHeader
        title="Knowledge Base"
        description="Browse the articles used by the TF-IDF retrieval pipeline."
      />

      {knowledgeQuery.data.length ===
      0 ? (
        <EmptyState
          title="Knowledge base is empty"
          description="Run the backend knowledge seed script before performing full analysis."
        />
      ) : (
        <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
          {knowledgeQuery.data.map(
            (article) => (
              <Card
                key={article.id}
                className="flex h-full flex-col p-6"
              >
                <div className="flex items-start gap-4">
                  <div className="rounded-lg bg-brand-50 p-3 text-brand-700">
                    <FileText
                      className="h-5 w-5"
                      aria-hidden="true"
                    />
                  </div>

                  <div className="min-w-0 flex-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="font-semibold text-slate-950">
                        {article.title}
                      </h2>

                      <Badge
                        value={
                          article.category
                        }
                      />
                    </div>

                    <p className="mt-3 text-sm leading-6 text-slate-600">
                      {article.summary}
                    </p>

                    <p className="mt-3 text-xs text-slate-400">
                      Source:{" "}
                      {
                        article.source_file
                      }
                    </p>
                  </div>
                </div>

                <div className="mt-auto border-t border-slate-200 pt-5">
                  <Button
                    variant="secondary"
                    onClick={() =>
                      setSelectedArticleId(
                        article.id,
                      )
                    }
                  >
                    <Eye
                      className="h-4 w-4"
                      aria-hidden="true"
                    />

                    View article
                  </Button>
                </div>
              </Card>
            ),
          )}
        </div>
      )}

      <KnowledgeArticleDialog
        articleId={selectedArticleId}
        open={
          selectedArticleId !== null
        }
        onOpenChange={(open) => {
          if (!open) {
            setSelectedArticleId(
              null,
            )
          }
        }}
      />
    </div>
  )
}
