import {
  screen,
} from "@testing-library/react"

import userEvent from "@testing-library/user-event"

import {
  Route,
  Routes,
} from "react-router"

import {
  describe,
  expect,
  test,
} from "vitest"

import {
  renderWithProviders,
} from "../test/render"

import {
  CreateTicketPage,
} from "./CreateTicketPage"

function renderCreateTicketPage() {
  return renderWithProviders(
    <Routes>
      <Route
        path="/tickets/new"
        element={
          <CreateTicketPage />
        }
      />

      <Route
        path="/tickets"
        element={
          <div>
            Ticket list page
          </div>
        }
      />

      <Route
        path="/tickets/:ticketId"
        element={
          <div>
            Ticket detail page
          </div>
        }
      />
    </Routes>,
    {
      route: "/tickets/new",
    },
  )
}

describe(
  "CreateTicketPage",
  () => {
    test(
      "shows validation errors for invalid values",
      async () => {
        const user =
          userEvent.setup()

        renderCreateTicketPage()

        await user.click(
          screen.getByRole(
            "button",
            {
              name:
                "Create Ticket",
            },
          ),
        )

        expect(
          await screen.findByText(
            /at least 3 characters/i,
          ),
        ).toBeInTheDocument()

        expect(
          screen.getByText(
            /at least 10 characters/i,
          ),
        ).toBeInTheDocument()
      },
    )

    test(
      "creates a ticket and navigates to detail",
      async () => {
        const user =
          userEvent.setup()

        renderCreateTicketPage()

        await user.type(
          screen.getByLabelText(
            "Title",
          ),
          "Charged twice",
        )

        await user.type(
          screen.getByLabelText(
            "Description",
          ),
          "My credit card was charged twice this month.",
        )

        await user.click(
          screen.getByRole(
            "button",
            {
              name:
                "Create Ticket",
            },
          ),
        )

        expect(
          await screen.findByText(
            "Ticket detail page",
          ),
        ).toBeInTheDocument()
      },
    )

    test(
      "returns to ticket list",
      async () => {
        const user =
          userEvent.setup()

        renderCreateTicketPage()

        await user.click(
          screen.getByRole(
            "link",
            {
              name:
                "Back to tickets",
            },
          ),
        )

        expect(
          screen.getByText(
            "Ticket list page",
          ),
        ).toBeInTheDocument()
      },
    )
  },
)