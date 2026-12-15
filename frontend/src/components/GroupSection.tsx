import type { GroupedExplanations } from '../types'
import ExplanationCard from './ExplanationCard'

interface Props {
  group: GroupedExplanations
  onCheck: (id: number, isRespect: boolean) => void
  onDownload: (id: number) => void
}

export default function GroupSection({ group, onCheck, onDownload }: Props) {
  return (
    <section className="mb-8">
      <h2 className="text-base font-semibold text-gray-800 mb-3 flex items-center gap-2">
        <span className="w-1 h-4 bg-blue-600 rounded" />
        {group.group_name}
        <span className="text-xs font-normal text-gray-400">
          ({group.explanations.length})
        </span>
      </h2>
      {group.explanations.map((item) => (
        <ExplanationCard
          key={item.explanatory_id}
          item={item}
          onCheck={onCheck}
          onDownload={onDownload}
        />
      ))}
    </section>
  )
}
