import { zodResolver } from "@hookform/resolvers/zod"

import { useMutation, useQueryClient } from "@tanstack/react-query"

import { useForm } from "react-hook-form"

import { useNavigate } from "react-router"

import * as z from "zod"

import { getErrorMessage } from "../api/client"

import { ticketKeys } from "../api/queryKeys"

import { createTicket } from "../api/tickets"

import { PageHeader } from "../components/layout/PageHeader"

import { Button } from "../components/ui/Button"

import { Card } from "../components/ui/Card"

import { toast } from "sonner"

const ticketSchema = z.object({
  title: z
    .string()
    .trim()
    .min(3, "Title must contain at least 3 characters")
    .max(200, "Title cannot exceed 200 characters"),

  description: z
    .string()
    .trim()
    .min(10, "Description must contain at least 10 characters")
    .max(5000, "Description cannot exceed 5000 characters"),
})

type TicketFormValues = z.infer<typeof ticketSchema>

export function CreateTicketPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<TicketFormValues>({
    resolver: zodResolver(ticketSchema),
    defaultValues: {
      title: "",
      description: "",
    },
  })

  const createMutation = useMutation({
    mutationFn: createTicket,

    onSuccess: async (
      ticket,
    ) => {
      toast.success(
        "Ticket created successfully",
      )

      await queryClient.invalidateQueries({
        queryKey:
          ticketKeys.lists(),
      })

      navigate(
        `/tickets/${ticket.id}`,
      )
    },

    onError: (error) => {
      toast.error(
        getErrorMessage(error),
      )
    },
  })

  const onSubmit = (values: TicketFormValues) => {
    createMutation.mutate(values)
  }

  return (
    <div className="mx-auto w-full max-w-5xl space-y-6">
      <PageHeader
        title="Create Ticket"
        description="Submit a customer issue for automatic classification and priority scoring."
        backTo="/tickets"
        backLabel="Back to tickets"
      />

      <Card className="w-full p-6 sm:p-8 lg:p-10">
        <form className="space-y-6" onSubmit={handleSubmit(onSubmit)}>
          <div>
            <label
              htmlFor="title"
              className="block text-sm font-semibold text-slate-700"
            >
              Title
            </label>

            <input
              id="title"
              {...register("title")}
              placeholder="Charged twice for subscription"
              className="focus:border-brand-500 focus:ring-brand-100 mt-2 w-full rounded-lg border border-slate-300 px-3 py-2.5 transition outline-none focus:ring-2"
            />

            {errors.title && (
              <p className="mt-2 text-sm text-red-600">
                {errors.title.message}
              </p>
            )}
          </div>

          <div>
            <label
              htmlFor="description"
              className="block text-sm font-semibold text-slate-700"
            >
              Description
            </label>

            <textarea
              id="description"
              rows={12}
              {...register("description")}
              placeholder="Describe what happened, what you expected, and any error messages."
              className="focus:border-brand-500 focus:ring-brand-100 mt-2 w-full resize-y rounded-lg border border-slate-300 px-3 py-2.5 transition outline-none focus:ring-2"
            />

            {errors.description && (
              <p className="mt-2 text-sm text-red-600">
                {errors.description.message}
              </p>
            )}
          </div>

          {createMutation.isError && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
              {getErrorMessage(createMutation.error)}
            </div>
          )}

          <div className="flex justify-end gap-3 border-t border-slate-200 pt-5">
            <Button variant="secondary" onClick={() => navigate("/tickets")}>
              Cancel
            </Button>

            <Button type="submit" disabled={createMutation.isPending}>
              {createMutation.isPending ? "Creating..." : "Create Ticket"}
            </Button>
          </div>
        </form>
      </Card>
    </div>
  )
}
