import type { ExplanationForAdmin } from '../types'

interface Props {
  item: ExplanationForAdmin
  onCheck: (id: number, isRespect: boolean) => void
  onDownload: (id: number) => void
}

export default function ExplanationCard({ item, onCheck, onDownload }: Props) {
  return (
    <div className="bg-white border rounded-lg p-4 mb-3">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            <span className="font-medium text-gray-900">{item.student_name}</span>
            <span className="text-xs text-gray-400">ID: {item.student_id}</span>
          </div>
          <p className="text-sm text-gray-600">
            {item.discipline_name} · {new Date(item.absence_date).toLocaleString('ru-RU')}
          </p>
          {item.cause && (
            <p className="text-sm text-gray-700 mt-2">
              <span className="text-gray-400">Причина:</span> {item.cause}
            </p>
          )}
          {item.actions && (
            <p className="text-sm text-gray-700">
              <span className="text-gray-400">Действия:</span> {item.actions}
            </p>
          )}
        </div>
        <span className="text-xs px-2 py-1 rounded-full bg-yellow-100 text-yellow-800">
          {item.status}
        </span>
      </div>

      <div className="flex items-center gap-2 mt-4 pt-3 border-t">
        {item.file_path && (
          <button
            onClick={() => onDownload(item.explanatory_id)}
            className="text-xs px-3 py-1.5 border rounded-md text-gray-600 hover:bg-gray-50"
          >
            Скачать файл
          </button>
        )}
        <button
          onClick={() => onCheck(item.explanatory_id, true)}
          className="text-xs px-3 py-1.5 bg-green-600 text-white rounded-md hover:bg-green-700"
        >
          Уважительная
        </button>
        <button
          onClick={() => onCheck(item.explanatory_id, false)}
          className="text-xs px-3 py-1.5 bg-red-600 text-white rounded-md hover:bg-red-700"
        >
          Неуважительная
        </button>
      </div>
    </div>
  )
}
