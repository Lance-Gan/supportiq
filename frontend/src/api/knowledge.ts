import { apiClient } from "./client"

import type {
  KnowledgeArticleDetail,
  KnowledgeArticleSummary,
} from "../types/knowledge"

export async function listKnowledgeArticles(): Promise<
  KnowledgeArticleSummary[]
> {
  const response =
    await apiClient.get<
      KnowledgeArticleSummary[]
    >(
      "/knowledge/articles",
    )

  return response.data
}

export async function getKnowledgeArticle(
  articleId: number,
): Promise<KnowledgeArticleDetail> {
  const response =
    await apiClient.get<
      KnowledgeArticleDetail
    >(
      `/knowledge/articles/${articleId}`,
    )

  return response.data
}