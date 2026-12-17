import { useEffect, useState, useCallback } from 'react';
import { AppLayout } from '../components/layout/AppLayout';
import { fetchApi } from '../api/client';
import type { GroupedExplanations, ExplanationForAdmin } from '../types/api';
import { ExplanationDetails } from '../components/explanations/ExplanationDetails';
import styles from './HeadPage.module.css';

interface GroupedByDate {
  date: string;
  items: ExplanationForAdmin[];
}

function groupByDate(explanations: ExplanationForAdmin[]): GroupedByDate[] {
  const map = new Map<string, ExplanationForAdmin[]>();
  explanations.forEach(exp => {
    const key = exp.absence_date.split('T')[0];
    if (!map.has(key)) map.set(key, []);
    map.get(key)!.push(exp);
  });
  return Array.from(map.entries()).map(([date, items]) => ({ date, items }));
}

export function HeadPage() {
  const [groups, setGroups] = useState<GroupedExplanations[]>([]);
  const [activeGroup, setActiveGroup] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const data = await fetchApi<GroupedExplanations[]>('/admin/explanations');
      setGroups(data);
      if (data.length > 0 && !activeGroup) setActiveGroup(data[0].group_name);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : 'Произошла ошибка');
    } finally {
      setLoading(false);
    }
  }, [activeGroup]);

  useEffect(() => {
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const currentGroup = groups.find(g => g.group_name === activeGroup);
  const groupedByDate = currentGroup ? groupByDate(currentGroup.explanations) : [];

  return (
    <AppLayout>
      <h2 className={styles.title}>Объяснительные на проверку</h2>
      {loading && <p>Загрузка...</p>}
      {error && <p className={styles.error}>{error}</p>}
      {!loading && groups.length === 0 && <p>Нет объяснительных на проверку.</p>}
      {groups.length > 0 && (
        <div className={styles.layout}>
          <aside className={styles.sidebar}>
            {groups.map(g => (
              <button
                key={g.group_name}
                className={`${styles.tab} ${activeGroup === g.group_name ? styles.active : ''}`}
                onClick={() => setActiveGroup(g.group_name)}
              >
                {g.group_name}
              </button>
            ))}
          </aside>
          <div className={styles.content}>
            {groupedByDate.map(group => (
              <div key={group.date} className={styles.card}>
                <div className={styles.cardHeader}>
                  <span className={styles.name}>{group.items[0].student_name}</span>
                  <span className={styles.date}>
                    {new Date(group.date).toLocaleDateString('ru-RU')}
                  </span>
                </div>
                <ExplanationDetails
                  explanations={group.items}
                  groupName={activeGroup || ''}
                  onChecked={load}
                />
              </div>
            ))}
          </div>
        </div>
      )}
    </AppLayout>
  );
}
