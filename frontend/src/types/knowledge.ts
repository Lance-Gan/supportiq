export interface KnowledgeArticleSummary {
  id: number
  slug: string
  title: string
  summary: string
  category: string
  source_file: string
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface KnowledgeArticleDetail
  extends KnowledgeArticleSummary {
  content: string
}