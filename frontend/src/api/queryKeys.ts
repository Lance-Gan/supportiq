import type { TicketListParams } from "../types/ticket"

export const ticketKeys = {
  all: ["tickets"] as const,

  lists: () => [...ticketKeys.all, "list"] as const,

  list: (params: TicketListParams) => [...ticketKeys.lists(), params] as const,

  details: () => [...ticketKeys.all, "detail"] as const,

  detail: (ticketId: number) => [...ticketKeys.details(), ticketId] as const,

  analysis: (ticketId: number) =>
    [...ticketKeys.all, "analysis", ticketId] as const,

  similar: (ticketId: number) =>
    [...ticketKeys.all, "similar", ticketId] as const,
}

export const knowledgeKeys = {
  all: ["knowledge"] as const,

  list: () => [...knowledgeKeys.all, "list"] as const,

  details: () => [...knowledgeKeys.all, "detail"] as const,

  detail: (articleId: number) =>
    [...knowledgeKeys.details(), articleId] as const,
}
