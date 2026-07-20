import type {
  ReactElement,
} from "react"

import {
  QueryClient,
  QueryClientProvider,
} from "@tanstack/react-query"

import {
  render,
} from "@testing-library/react"

import {
  MemoryRouter,
} from "react-router"

interface RenderOptions {
  route?: string
}

export function createTestQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        gcTime: 0,
      },

      mutations: {
        retry: false,
      },
    },
  })
}

export function renderWithProviders(
  ui: ReactElement,
  options: RenderOptions = {},
) {
  const queryClient =
    createTestQueryClient()

  const route =
    options.route ?? "/"

  return {
    queryClient,

    ...render(
      <QueryClientProvider
        client={queryClient}
      >
        <MemoryRouter
          initialEntries={[
            route,
          ]}
        >
          {ui}
        </MemoryRouter>
      </QueryClientProvider>,
    ),
  }
}