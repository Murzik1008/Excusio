import { useEffect, useState, useCallback } from 'react';
import { AppLayout } from '../components/layout/AppLayout';
import { fetchApi } from '../api/client';
import type { GroupedExplanations } from '../types/api';
import { ExplanationDetails } from '../components/explanations/ExplanationDetails';
import styles from './HeadPage.module.css';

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
    void load();
  }, [load]);

  const currentGroup = groups.find(g => g.group_name === activeGroup);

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
            {currentGroup && currentGroup.explanations.map(exp => (
              <div key={exp.explanatory_id} className={styles.card}>
                <div className={styles.cardHeader}>
                  <span className={styles.name}>{exp.student_name}</span>
                  <span className={styles.date}>{new Date(exp.absence_date).toLocaleDateString('ru-RU')}</span>
                </div>
                <ExplanationDetails explanation={exp} onChecked={load} />
              </div>
            ))}
          </div>
        </div>
      )}
    </AppLayout>
  );
}
