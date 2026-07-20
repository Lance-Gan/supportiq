import type {
  KnowledgeArticleDetail,
  KnowledgeArticleSummary,
} from "../../types/knowledge"

export const passwordArticleSummary: KnowledgeArticleSummary = {
  id: 1,
  slug: "password-reset",

  title:
    "Password Reset and Missing Email",

  summary:
    "Reset a password and troubleshoot missing reset emails.",

  category: "Account",

  source_file:
    "password_reset.md",

  is_active: true,

  created_at:
    "2026-07-21T02:00:00",

  updated_at:
    "2026-07-21T02:00:00",
}

export const passwordArticleDetail: KnowledgeArticleDetail = {
  ...passwordArticleSummary,

  content:
    "# Password Reset\n\n" +
    "1. Open the sign-in page.\n" +
    "2. Select Forgot password.\n" +
    "3. Check the spam folder.",
}