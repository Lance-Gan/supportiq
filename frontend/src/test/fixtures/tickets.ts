import type { Ticket, TicketListResponse } from "../../types/ticket"
import type { FullAnalysis, SimilarTicketList } from "../../types/analysis"

export const similarTicketResponse: SimilarTicketList = {
  ticket_id: 101,

  items: [
    {
      ticket_id: 88,
      title: "Duplicate subscription payment",
      status: "resolved",
      category: "Billing",
      priority: "high",
      similarity_score: 0.89,
      rank_position: 1,
    },
  ],
}

export const billingTicket: Ticket = {
  id: 101,

  title: "Charged twice for subscription",

  description: "My credit card was charged twice this month.",

  category: "Billing",
  category_confidence: 0.78,

  priority: "high",
  priority_score: 60,

  matched_keywords: ["charged twice", "charged"],

  priority_reasons: ["High-impact signal", "Billing category risk"],

  analyzed_at: "2026-07-21T02:00:00",

  status: "open",

  created_at: "2026-07-21T02:00:00",

  updated_at: "2026-07-21T02:00:00",
}

export const ticketListResponse: TicketListResponse = {
  items: [billingTicket],

  total: 1,
  page: 1,
  page_size: 10,
  pages: 1,
}

export const fullAnalysisResponse: FullAnalysis = {
  ticket_id: 101,

  title: "Charged twice for subscription",

  category: "Billing",
  category_confidence: 0.78,

  priority: "high",
  priority_score: 60,

  missing_information: [],
  completeness_score: 1,

  retrieval_method: "hybrid",
  retrieved_article_count: 1,

  related_articles: [
    {
      article_id: 2,

      title: "Duplicate Charge Policy",

      category: "Billing",

      summary: "How duplicate subscription charges are reviewed.",

      similarity_score: 0.97,

      keyword_score: 0.41,
      semantic_score: 0.86,
      hybrid_score: 0.97,

      rank_position: 1,
    },
  ],

  suggested_reply:
    "Hi, thanks for reaching out. We will review the duplicate charge.",

  analysis_version: "rules-hybrid-bge-v2",

  analyzed_at: "2026-07-21T02:00:00",
}
