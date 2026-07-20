import { Link } from "react-router"

import { Button } from "../components/ui/Button"

export function NotFoundPage() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <p className="text-brand-700 text-sm font-semibold">404</p>

      <h1 className="mt-3 text-3xl font-bold">Page not found</h1>

      <p className="mt-3 max-w-md text-slate-500">
        The page you requested does not exist or may have been moved.
      </p>

      <Link to="/dashboard" className="mt-6">
        <Button>Return to Dashboard</Button>
      </Link>
    </div>
  )
}
