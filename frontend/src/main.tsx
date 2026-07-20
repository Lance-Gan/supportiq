import { StrictMode } from "react"

import { QueryClient, QueryClientProvider } from "@tanstack/react-query"

import { ReactQueryDevtools } from "@tanstack/react-query-devtools"

import { createRoot } from "react-dom/client"

import { BrowserRouter } from "react-router"

import { Toaster } from "sonner"

import App from "./App"
import "./index.css"

import {
  ErrorBoundary,
} from "react-error-boundary"

import {
  ApplicationErrorFallback,
} from "./components/errors/ApplicationErrorFallback"

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000,
      retry: 1,
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: 0,
    },
  },
})

const rootElement = document.getElementById("root")

if (!rootElement) {
  throw new Error("Root element was not found")
}

createRoot(rootElement).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <ErrorBoundary
        FallbackComponent={
          ApplicationErrorFallback
        }
        onReset={() => {
          window.location.assign(
            "/dashboard",
          )
        }}
      >
        <BrowserRouter>
          <App />
        </BrowserRouter>
      </ErrorBoundary>

      <Toaster
        richColors
        closeButton
        position="top-right"
      />

      {import.meta.env.DEV && <ReactQueryDevtools initialIsOpen={false} />}
    </QueryClientProvider>
  </StrictMode>,
)
