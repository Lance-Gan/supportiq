import { ApiError, apiClient } from "./client"

import type {
  Ticket,
  TicketCreateInput,
  TicketListParams,
  TicketListResponse,
  TicketStatus,
} from "../types/ticket"

import type { FullAnalysis, SimilarTicketList } from "../types/analysis"

export async function listTickets(
  params: TicketListParams = {},
): Promise<TicketListResponse> {
  const response = await apiClient.get<TicketListResponse>("/tickets", {
    params,
  })

  return response.data
}

export async function getTicket(ticketId: number): Promise<Ticket> {
  const response = await apiClient.get<Ticket>(`/tickets/${ticketId}`)

  return response.data
}

export async function createTicket(input: TicketCreateInput): Promise<Ticket> {
  const response = await apiClient.post<Ticket>("/tickets", input)

  return response.data
}

export async function updateTicketStatus(options: {
  ticketId: number
  status: TicketStatus
}): Promise<Ticket> {
  const response = await apiClient.patch<Ticket>(
    `/tickets/${options.ticketId}/status`,
    {
      status: options.status,
    },
  )

  return response.data
}

export async function runFullAnalysis(ticketId: number): Promise<FullAnalysis> {
  const response = await apiClient.post<FullAnalysis>(
    `/tickets/${ticketId}/full-analysis`,
  )

  return response.data
}

export async function getSavedAnalysis(
  ticketId: number,
): Promise<FullAnalysis | null> {
  try {
    const response = await apiClient.get<FullAnalysis>(
      `/tickets/${ticketId}/analysis`,
    )

    return response.data
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      return null
    }

    throw error
  }
}

export async function getSimilarTickets(
  ticketId: number,
): Promise<SimilarTicketList> {
  const response = await apiClient.get<SimilarTicketList>(
    `/tickets/${ticketId}/similar`,
    {
      params: {
        top_k: 5,
        resolved_only: true,
      },
    },
  )

  return response.data
}
