import { useEffect, useState, useCallback } from 'react';
import { AppLayout } from '../components/layout/AppLayout';
import { fetchApi } from '../api/client';
import type { ExplanationDraft } from '../types/api';
import { ExplanationForm } from '../components/explanations/ExplanationForm';
import styles from './StudentPage.module.css';

interface GroupedByDate {
  date: string;
  items: ExplanationDraft[];
}

export function StudentPage() {
  const [drafts, setDrafts] = useState<GroupedByDate[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchApi<ExplanationDraft[]>('/student/explanations/my-drafts');
      const grouped = new Map<string, ExplanationDraft[]>();
      data.forEach(item => {
        const key = item.absence_date.split('T')[0];
        if (!grouped.has(key)) grouped.set(key, []);
        grouped.get(key)!.push(item);
      });
      setDrafts(Array.from(grouped.entries()).map(([date, items]) => ({ date, items })));
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Произошла ошибка');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return (
    <AppLayout>
      <h2 className={styles.title}>Мои прогулы</h2>
      {loading && <p>Загрузка...</p>}
      {error && <p className={styles.error}>{error}</p>}
      {!loading && drafts.length === 0 && <p>У вас нет активных объяснительных.</p>}
      <div className={styles.stack}>
        {drafts.map(group => (
          <div key={group.date} className={styles.card}>
            <div className={styles.date}>{new Date(group.date).toLocaleDateString('ru-RU')}</div>
            <ul className={styles.disciplines}>
              {group.items.map(i => <li key={i.explanatory_id}>{i.discipline_name}</li>)}
            </ul>
            <ExplanationForm
              explanatoryIds={group.items.map(i => i.explanatory_id)}
              onSubmitted={load}
            />
          </div>
        ))}
      </div>
    </AppLayout>
  );
}
