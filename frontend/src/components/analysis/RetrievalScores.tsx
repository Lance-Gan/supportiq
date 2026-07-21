interface ScoreRowProps {
  label: string
  value: number | null
}

function ScoreRow({ label, value }: ScoreRowProps) {
  if (value === null) {
    return null
  }

  const percentage = Math.round(Math.max(0, Math.min(1, value)) * 100)

  return (
    <div>
      <div className="flex items-center justify-between text-xs">
        <span className="text-slate-500">{label}</span>

        <span className="font-semibold text-slate-700">{percentage}%</span>
      </div>

      <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-slate-100">
        <div
          className="bg-brand-600 h-full rounded-full"
          style={{
            width: `${percentage}%`,
          }}
        />
      </div>
    </div>
  )
}

interface RetrievalScoresProps {
  keywordScore: number | null
  semanticScore: number | null
  hybridScore: number | null
}

export function RetrievalScores({
  keywordScore,
  semanticScore,
  hybridScore,
}: RetrievalScoresProps) {
  return (
    <div className="mt-4 grid gap-3 sm:grid-cols-3">
      <ScoreRow label="Keyword" value={keywordScore} />

      <ScoreRow label="Semantic" value={semanticScore} />

      <ScoreRow label="Hybrid" value={hybridScore} />
    </div>
  )
}
