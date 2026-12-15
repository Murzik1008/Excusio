import { useEffect, useState } from 'react'
import { adminApi } from '../api/explanations'
import type { GroupedExplanations } from '../types'
import GroupSection from '../components/GroupSection'

export default function AdminExplanations() {
  const [groups, setGroups] = useState<GroupedExplanations[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [syncing, setSyncing] = useState(false)

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await adminApi.getExplanations()
      setGroups(data)
    } catch {
      setError('Не удалось загрузить объяснительные')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleCheck = async (id: number, isRespect: boolean) => {
    try {
      await adminApi.checkExplanation(id, { is_respect: isRespect })
      await load()
    } catch {
      alert('Ошибка при проверке')
    }
  }

  const handleDownload = async (id: number) => {
    try {
      const blob = await adminApi.downloadFile(id)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `explanation_${id}`
      a.click()
      window.URL.revokeObjectURL(url)
    } catch {
      alert('Ошибка при скачивании')
    }
  }

  const handleSync = async () => {
    setSyncing(true)
    try {
      await adminApi.triggerSync()
      await load()
    } catch {
      alert('Ошибка синхронизации')
    } finally {
      setSyncing(false)
    }
  }

  if (loading) {
    return <div className="text-center py-12 text-gray-400">Загрузка...</div>
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-xl font-semibold text-gray-900">Объяснительные</h1>
        <button
          onClick={handleSync}
          disabled={syncing}
          className="text-sm px-4 py-2 bg-gray-800 text-white rounded-lg hover:bg-gray-700 disabled:opacity-50"
        >
          {syncing ? 'Синхронизация...' : 'Синхронизировать'}
        </button>
      </div>

      {error && (
        <div className="mb-4 text-sm text-red-600 bg-red-50 px-4 py-2 rounded">{error}</div>
      )}

      {groups.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          Нет объяснительных со статусом SUBMITTED
        </div>
      ) : (
        groups.map((g) => (
          <GroupSection
            key={g.group_name}
            group={g}
            onCheck={handleCheck}
            onDownload={handleDownload}
          />
        ))
      )}
    </div>
  )
}
