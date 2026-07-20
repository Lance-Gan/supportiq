import {
  screen,
} from "@testing-library/react"

import userEvent from "@testing-library/user-event"

import {
  describe,
  expect,
  test,
} from "vitest"

import {
  renderWithProviders,
} from "../test/render"

import {
  KnowledgeBasePage,
} from "./KnowledgeBasePage"

import {
  HttpResponse,
  http,
} from "msw"

import {
  server,
} from "../test/mocks/server"

describe(
  "KnowledgeBasePage",
  () => {
    test(
      "loads article summaries",
      async () => {
        renderWithProviders(
          <KnowledgeBasePage />,
          {
            route:
              "/knowledge",
          },
        )

        expect(
          await screen.findByText(
            "Password Reset and Missing Email",
          ),
        ).toBeInTheDocument()

        expect(
          screen.queryByText(
            "Open the sign-in page.",
          ),
        ).not.toBeInTheDocument()
      },
    )

    test(
      "loads full article after clicking view",
      async () => {
        const user =
          userEvent.setup()

        renderWithProviders(
          <KnowledgeBasePage />,
          {
            route:
              "/knowledge",
          },
        )

        await screen.findByText(
          "Password Reset and Missing Email",
        )

        await user.click(
          screen.getByRole(
            "button",
            {
              name:
                "View article",
            },
          ),
        )

        expect(
          await screen.findByRole(
            "dialog",
          ),
        ).toBeInTheDocument()

        expect(
          await screen.findByText(
            /Open the sign-in page/i,
          ),
        ).toBeInTheDocument()
      },
    )

    test(
        "shows an error when the API fails",
        async () => {
            server.use(
            http.get(
                "http://127.0.0.1:8000/knowledge/articles",
                () => {
                return HttpResponse.json(
                    {
                    error: {
                        code:
                        "internal_server_error",

                        message:
                        "Knowledge API failed",

                        request_id:
                        "msw-knowledge-error",
                    },
                    },
                    {
                    status: 500,
                    },
                )
                },
            ),
            )

            renderWithProviders(
            <KnowledgeBasePage />,
            {
                route: "/knowledge",
            },
            )

            expect(
            await screen.findByText(
                /Knowledge API failed/i,
            ),
            ).toBeInTheDocument()

            expect(
            screen.getByText(
                /msw-knowledge-error/i,
            ),
            ).toBeInTheDocument()
        },
      )
  },
)