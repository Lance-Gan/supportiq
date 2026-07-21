import { BookOpen, Gauge, PlusCircle, TicketCheck } from "lucide-react"

import { NavLink, Outlet } from "react-router"

import { cn } from "../../utils/cn"

const navigation = [
  {
    name: "Dashboard",
    path: "/dashboard",
    icon: Gauge,
  },
  {
    name: "Tickets",
    path: "/tickets",
    icon: TicketCheck,
  },
  {
    name: "Create Ticket",
    path: "/tickets/new",
    icon: PlusCircle,
  },
  {
    name: "Knowledge Base",
    path: "/knowledge",
    icon: BookOpen,
  },
]

function NavigationLinks() {
  return navigation.map((item) => {
    const Icon = item.icon

    return (
      <NavLink
        key={item.path}
        to={item.path}
        className={({ isActive }) =>
          cn(
            "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition",
            isActive
              ? "bg-brand-50 text-brand-700"
              : "text-slate-600 hover:bg-slate-100 hover:text-slate-950",
          )
        }
      >
        <Icon className="h-5 w-5" aria-hidden="true" />

        {item.name}
      </NavLink>
    )
  })
}

export function AppShell() {
  return (
    <div className="min-h-screen bg-slate-50">
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 border-r border-slate-200 bg-white lg:block">
        <div className="flex h-16 items-center border-b border-slate-200 px-6">
          <div>
            <p className="text-brand-700 font-bold">SupportIQ</p>

            <p className="text-xs text-slate-500">Ticket Intelligence</p>
          </div>
        </div>

        <nav className="space-y-1 p-4">
          <NavigationLinks />
        </nav>

        <div className="absolute inset-x-4 bottom-4 rounded-lg bg-slate-50 p-4">
          <p className="text-xs font-semibold text-slate-700">
            CloudNote Support
          </p>

          <p className="mt-1 text-xs text-slate-500">
            Rules + Hybrid Semantic Search
          </p>
        </div>
      </aside>

      <div className="lg:pl-64">
        <header className="border-b border-slate-200 bg-white lg:hidden">
          <div className="px-4 py-4">
            <p className="text-brand-700 font-bold">SupportIQ</p>
          </div>

          <nav className="flex gap-1 overflow-x-auto px-3 pb-3">
            <NavigationLinks />
          </nav>
        </header>

        <main className="mx-auto max-w-7xl p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
