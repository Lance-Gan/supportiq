export interface ApiErrorDetail {
  type?: string
  loc?: Array<string | number>
  msg?: string
  input?: unknown
}

export interface ApiErrorBody {
  code: string
  message: string
  request_id: string
  details?: ApiErrorDetail[]
}

export interface ApiErrorResponse {
  error: ApiErrorBody
}
