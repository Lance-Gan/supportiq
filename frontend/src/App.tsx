import { Navigate, Route, Routes } from "react-router"

import { AppShell } from "./components/layout/AppShell"

import { CreateTicketPage } from "./pages/CreateTicketPage"

import { DashboardPage } from "./pages/DashboardPage"

import { KnowledgeBasePage } from "./pages/KnowledgeBasePage"

import { NotFoundPage } from "./pages/NotFoundPage"

import { TicketDetailPage } from "./pages/TicketDetailPage"

import { TicketListPage } from "./pages/TicketListPage"

function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route index element={<Navigate to="/dashboard" replace />} />

        <Route path="/dashboard" element={<DashboardPage />} />

        <Route path="/tickets" element={<TicketListPage />} />

        <Route path="/tickets/new" element={<CreateTicketPage />} />

        <Route path="/tickets/:ticketId" element={<TicketDetailPage />} />

        <Route path="/knowledge" element={<KnowledgeBasePage />} />

        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  )
}

export default App
