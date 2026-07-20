import { apiClient } from "./client"

import type { KnowledgeArticle } from "../types/knowledge"

interface KnowledgeArticleListResponse {
  items: KnowledgeArticle[]
}

export async function listKnowledgeArticles(): Promise<KnowledgeArticle[]> {
  const response = await apiClient.get<KnowledgeArticleListResponse>(
    "/knowledge/articles",
  )

  return response.data.items
}
