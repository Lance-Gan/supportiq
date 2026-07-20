export type TicketStatus = "open" | "in_progress" | "resolved" | "closed"

export type TicketPriority = "low" | "medium" | "high" | "urgent"

export interface Ticket {
  id: number
  title: string
  description: string

  category: string | null
  category_confidence: number | null

  priority: TicketPriority | null
  priority_score: number | null

  matched_keywords: string[] | null
  priority_reasons: string[] | null
  analyzed_at: string | null

  status: TicketStatus
  created_at: string
  updated_at: string
}

export interface TicketListResponse {
  items: Ticket[]
  total: number
  page: number
  page_size: number
  pages: number
}

export interface TicketCreateInput {
  title: string
  description: string
}

export interface TicketListParams {
  page?: number
  page_size?: number
  status?: TicketStatus | ""
  category?: string
  priority?: TicketPriority | ""
  search?: string
  sort_by?: "id" | "created_at" | "updated_at"
  sort_order?: "asc" | "desc"
}
