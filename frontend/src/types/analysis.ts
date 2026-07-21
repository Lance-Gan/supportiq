export interface RelatedArticle {
  article_id: number
  title: string
  category: string
  summary: string

  similarity_score: number

  keyword_score: number | null
  semantic_score: number | null
  hybrid_score: number | null

  rank_position: number
}

export interface FullAnalysis {
  ticket_id: number
  title: string

  category: string
  category_confidence: number

  priority: string
  priority_score: number

  missing_information: string[]
  completeness_score: number

  retrieval_method: string
  retrieved_article_count: number

  related_articles: RelatedArticle[]

  suggested_reply: string

  analysis_version: string
  analyzed_at: string
}

export interface SimilarTicket {
  ticket_id: number
  title: string
  status: string
  category: string
  priority: string
  similarity_score: number
  rank_position: number
}

export interface SimilarTicketList {
  ticket_id: number
  items: SimilarTicket[]
}
