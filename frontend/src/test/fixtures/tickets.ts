import type {
  Ticket,
  TicketListResponse,
} from "../../types/ticket"

export const billingTicket: Ticket = {
  id: 101,

  title:
    "Charged twice for subscription",

  description:
    "My credit card was charged twice this month.",

  category: "Billing",
  category_confidence: 0.78,

  priority: "high",
  priority_score: 60,

  matched_keywords: [
    "charged twice",
    "charged",
  ],

  priority_reasons: [
    "High-impact signal",
    "Billing category risk",
  ],

  analyzed_at:
    "2026-07-21T02:00:00",

  status: "open",

  created_at:
    "2026-07-21T02:00:00",

  updated_at:
    "2026-07-21T02:00:00",
}

export const ticketListResponse: TicketListResponse = {
  items: [
    billingTicket,
  ],

  total: 1,
  page: 1,
  page_size: 10,
  pages: 1,
}