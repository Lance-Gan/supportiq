import * as Dialog from "@radix-ui/react-dialog"

import { useQuery } from "@tanstack/react-query"

import {
  FileText,
  X,
} from "lucide-react"

import {
  getErrorMessage,
} from "../../api/client"

import {
  getKnowledgeArticle,
} from "../../api/knowledge"

import {
  knowledgeKeys,
} from "../../api/queryKeys"

import { Badge } from "../ui/Badge"
import { ErrorState } from "../ui/ErrorState"
import { LoadingState } from "../ui/LoadingState"

interface KnowledgeArticleDialogProps {
  articleId: number | null
  open: boolean
  onOpenChange: (
    open: boolean,
  ) => void
}

export function KnowledgeArticleDialog({
  articleId,
  open,
  onOpenChange,
}: KnowledgeArticleDialogProps) {
  const articleQuery = useQuery({
    queryKey:
      knowledgeKeys.detail(
        articleId ?? 0,
      ),

    queryFn: () =>
      getKnowledgeArticle(
        articleId as number,
      ),

    enabled:
      open &&
      articleId !== null,
  })

  return (
    <Dialog.Root
      open={open}
      onOpenChange={onOpenChange}
    >
      <Dialog.Portal>
        <Dialog.Overlay className="fixed inset-0 z-40 bg-slate-950/50 backdrop-blur-sm" />

        <Dialog.Content className="fixed left-1/2 top-1/2 z-50 flex max-h-[90vh] w-[calc(100%-2rem)] max-w-4xl -translate-x-1/2 -translate-y-1/2 flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl focus:outline-none">
          <div className="flex items-start justify-between gap-4 border-b border-slate-200 px-6 py-5">
            <div className="flex min-w-0 items-start gap-3">
              <div className="rounded-lg bg-brand-50 p-2.5 text-brand-700">
                <FileText
                  className="h-5 w-5"
                  aria-hidden="true"
                />
              </div>

              <div className="min-w-0">
                <Dialog.Title className="text-lg font-semibold text-slate-950">
                  {articleQuery.data?.title ??
                    "Knowledge article"}
                </Dialog.Title>

                <Dialog.Description className="mt-1 text-sm text-slate-500">
                  {articleQuery.data?.summary ??
                    "Loading the complete article content."}
                </Dialog.Description>
              </div>
            </div>

            <Dialog.Close
              aria-label="Close article"
              className="rounded-lg p-2 text-slate-500 transition hover:bg-slate-100 hover:text-slate-900 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500"
            >
              <X
                className="h-5 w-5"
                aria-hidden="true"
              />
            </Dialog.Close>
          </div>

          <div className="min-h-0 flex-1 overflow-y-auto p-6">
            {articleQuery.isPending && (
              <LoadingState message="Loading article content..." />
            )}

            {articleQuery.isError && (
              <ErrorState
                message={getErrorMessage(
                  articleQuery.error,
                )}
                onRetry={() =>
                  void articleQuery.refetch()
                }
              />
            )}

            {articleQuery.data && (
              <article>
                <div className="flex flex-wrap items-center gap-3">
                  <Badge
                    value={
                      articleQuery.data
                        .category
                    }
                  />

                  <span className="text-xs text-slate-500">
                    Source:{" "}
                    {
                      articleQuery.data
                        .source_file
                    }
                  </span>
                </div>

                <div className="mt-6 whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-5 text-sm leading-7 text-slate-700">
                  {
                    articleQuery.data
                      .content
                  }
                </div>
              </article>
            )}
          </div>
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  )
}