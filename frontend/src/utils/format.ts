const TIME_ZONE_SUFFIX_PATTERN = /(Z|[+-]\d{2}:\d{2})$/i

function normalizeApiDateTime(value: string): string {
  const normalizedValue = value.trim()

  if (TIME_ZONE_SUFFIX_PATTERN.test(normalizedValue)) {
    return normalizedValue
  }

  return `${normalizedValue}Z`
}

export function formatDateTime(value: string | null): string {
  if (!value) {
    return "Not available"
  }

  const date = new Date(normalizeApiDateTime(value))

  if (Number.isNaN(date.getTime())) {
    return value
  }

  return new Intl.DateTimeFormat("en-AU", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date)
}

export function formatPercent(value: number | null): string {
  if (value === null) {
    return "Not available"
  }

  return `${Math.round(value * 100)}%`
}

export function formatLabel(value: string): string {
  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase())
}
