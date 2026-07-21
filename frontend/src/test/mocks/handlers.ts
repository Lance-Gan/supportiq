import { HttpResponse, http } from "msw"

import {
  passwordArticleDetail,
  passwordArticleSummary,
} from "../fixtures/knowledge"

import {
  billingTicket,
  fullAnalysisResponse,
  similarTicketResponse,
  ticketListResponse,
} from "../fixtures/tickets"

const apiBaseUrl = "http://127.0.0.1:8000"

export const handlers = [
  http.get(`${apiBaseUrl}/tickets`, () => {
    return HttpResponse.json(ticketListResponse)
  }),

  http.get(`${apiBaseUrl}/tickets/:ticketId`, () => {
    return HttpResponse.json(billingTicket)
  }),

  http.post(`${apiBaseUrl}/tickets`, async ({ request }) => {
    const input = (await request.json()) as {
      title: string
      description: string
    }

    return HttpResponse.json(
      {
        ...billingTicket,
        id: 202,
        title: input.title,
        description: input.description,
      },
      {
        status: 201,
      },
    )
  }),

  http.get(`${apiBaseUrl}/tickets/:ticketId/analysis`, () => {
    return HttpResponse.json(fullAnalysisResponse)
  }),

  http.post(`${apiBaseUrl}/tickets/:ticketId/full-analysis`, () => {
    return HttpResponse.json(fullAnalysisResponse)
  }),

  http.get(`${apiBaseUrl}/tickets/:ticketId/similar`, () => {
    return HttpResponse.json(similarTicketResponse)
  }),

  http.get(`${apiBaseUrl}/knowledge/articles`, () => {
    return HttpResponse.json([passwordArticleSummary])
  }),

  http.get(`${apiBaseUrl}/knowledge/articles/:articleId`, () => {
    return HttpResponse.json(passwordArticleDetail)
  }),
]
